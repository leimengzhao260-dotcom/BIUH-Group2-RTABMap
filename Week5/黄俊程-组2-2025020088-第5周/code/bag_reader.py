#!/usr/bin/env python3
"""Minimal, dependency-free reader for the ROS 1 bag used in Week 5.

The course bag is a ROSBAG V2.0 file whose chunks are compressed with LZ4
frames.  The lab machines have no ROS/rosbag Python package, so this module
implements the small part of the format that Week 5 needs:

* container: bag header, CHUNK, CONNECTION and MSG_DATA records;
* compression: uncompressed / LZ4 frame (pure Python block decoder);
* messages: sensor_msgs/LaserScan, nav_msgs/Odometry and
  tf2_msgs/TFMessage (used by /tf and /tf_static).

All timestamps are kept as integer nanoseconds since the Unix epoch.  The
seconds and nanoseconds fields are never converted to float.
"""

from __future__ import annotations

import bz2
import math
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO, Iterable

OPS = {
    0x02: "MSG_DATA",
    0x03: "FILE_HEADER",
    0x04: "INDEX_DATA",
    0x05: "CHUNK",
    0x06: "CHUNK_INFO",
    0x07: "CONNECTION",
}


@dataclass
class Connection:
    conn_id: int
    topic: str
    msg_type: str
    md5sum: str
    message_definition: str
    callerid: str
    latching: str


@dataclass
class RawMessage:
    conn_id: int
    topic: str
    bag_time_ns: int
    data: bytes


@dataclass
class Bag:
    path: Path
    file_size: int
    connections: dict[int, Connection]
    messages: list[RawMessage]
    chunk_count: int


def _parse_header(buf: bytes, pos: int = 0, length: int | None = None) -> dict[str, bytes]:
    """Parse ROS bag header fields: repeated (uint32 length, name=value)."""
    if length is None:
        length = len(buf)
    fields: dict[str, bytes] = {}
    p = pos
    end = pos + length
    while p < end:
        (field_len,) = struct.unpack_from("<I", buf, p)
        p += 4
        field = buf[p:p + field_len]
        p += field_len
        name, _, value = field.partition(b"=")
        fields[name.decode("utf-8")] = value
    if p != end:
        raise ValueError("truncated bag header")
    return fields


def _lz4_block(src: bytes, out: bytearray) -> None:
    """Decode one raw LZ4 block and append the result to ``out``."""
    i = 0
    n = len(src)
    while i < n:
        token = src[i]
        i += 1

        literal_len = token >> 4
        if literal_len == 15:
            while True:
                b = src[i]
                i += 1
                literal_len += b
                if b != 255:
                    break
        out += src[i:i + literal_len]
        i += literal_len
        if i >= n:
            break

        offset = src[i] | (src[i + 1] << 8)
        i += 2
        if offset == 0:
            raise ValueError("invalid LZ4 match offset 0")
        match_len = token & 15
        if match_len == 15:
            while True:
                b = src[i]
                i += 1
                match_len += b
                if b != 255:
                    break
        match_len += 4
        start = len(out) - offset
        if start < 0:
            raise ValueError("invalid LZ4 match before start of block")
        if offset >= match_len:
            out += out[start:start + match_len]
        else:  # overlapping run, must copy byte by byte
            for k in range(match_len):
                out.append(out[start + k])


def lz4_frame_decompress(src: bytes) -> bytes:
    """Decode the LZ4 frame format written by rosbag/roslz4."""
    if src[:4] != b"\x04\x22\x4d\x18":
        raise ValueError("not an LZ4 frame")
    p = 4
    flg = src[p]
    bd = src[p + 1]
    p += 2
    version = (flg >> 6) & 3
    if version != 1:
        raise ValueError(f"unsupported LZ4 frame version {version}")
    block_independent = bool(flg & 0x20)
    block_checksum = bool(flg & 0x10)
    has_content_size = bool(flg & 0x08)
    content_checksum = bool(flg & 0x04)
    has_dict_id = bool(flg & 0x01)
    if has_content_size:
        p += 8
    if has_dict_id:
        p += 4
    p += 1  # header checksum
    out = bytearray()
    while True:
        (block_size,) = struct.unpack_from("<I", src, p)
        p += 4
        if block_size == 0:
            break
        uncompressed = bool(block_size & 0x80000000)
        block_size &= 0x7FFFFFFF
        block = src[p:p + block_size]
        p += block_size
        if block_checksum:
            p += 4
        if uncompressed:
            out += block
        elif block_independent:
            _lz4_block(block, out)
        else:
            raise ValueError("linked LZ4 blocks are not supported")
    if content_checksum:
        p += 4
    if bd & 0x07:  # reserved bits must be zero in a valid frame
        raise ValueError("invalid LZ4 frame descriptor")
    return bytes(out)


def _decompress(data: bytes, compression: str, expected_size: int | None) -> bytes:
    if compression == "none":
        raw = data
    elif compression == "lz4":
        raw = lz4_frame_decompress(data)
    elif compression == "bz2":
        raw = bz2.decompress(data)
    else:
        raise ValueError(f"unsupported chunk compression {compression!r}")
    if expected_size is not None and len(raw) != expected_size:
        raise ValueError(f"chunk size mismatch: {len(raw)} != {expected_size}")
    return raw


def _iter_records(buf: bytes, pos: int = 0) -> Iterable[tuple[dict[str, bytes], bytes]]:
    while pos < len(buf):
        (header_len,) = struct.unpack_from("<I", buf, pos)
        header = _parse_header(buf, pos + 4, header_len)
        pos += 4 + header_len
        (data_len,) = struct.unpack_from("<I", buf, pos)
        pos += 4
        yield header, buf[pos:pos + data_len]
        pos += data_len


def _connection_from_record(header: dict[str, bytes], data: bytes) -> Connection:
    info = _parse_header(data)
    return Connection(
        conn_id=int.from_bytes(header["conn"], "little"),
        topic=header.get("topic", b"").decode("utf-8"),
        msg_type=info.get("type", b"").decode("utf-8"),
        md5sum=info.get("md5sum", b"").decode("utf-8"),
        message_definition=info.get("message_definition", b"").decode("utf-8", "replace"),
        callerid=info.get("callerid", b"").decode("utf-8"),
        latching=info.get("latching", b"").decode("utf-8"),
    )


def read_bag(path: str | Path) -> Bag:
    path = Path(path)
    data = path.read_bytes()
    if not data.startswith(b"#ROSBAG V2.0\n"):
        raise ValueError("only ROSBAG V2.0 is supported")
    connections: dict[int, Connection] = {}
    messages: list[RawMessage] = []
    chunk_count = 0
    pos = len(b"#ROSBAG V2.0\n")
    while pos < len(data):
        (header_len,) = struct.unpack_from("<I", data, pos)
        header = _parse_header(data, pos + 4, header_len)
        pos += 4 + header_len
        (data_len,) = struct.unpack_from("<I", data, pos)
        pos += 4
        payload = data[pos:pos + data_len]
        pos += data_len
        op = header["op"][0]
        if op == 0x05:  # CHUNK
            chunk_count += 1
            compression = header.get("compression", b"none").decode("ascii")
            expected = int.from_bytes(header.get("size", b"\x00\x00\x00\x00"), "little")
            raw = _decompress(payload, compression, expected)
            for inner_header, inner_payload in _iter_records(raw):
                inner_op = inner_header["op"][0]
                if inner_op == 0x07:  # CONNECTION
                    conn = _connection_from_record(inner_header, inner_payload)
                    connections[conn.conn_id] = conn
                elif inner_op == 0x02:  # MSG_DATA
                    conn_id = int.from_bytes(inner_header["conn"], "little")
                    sec, nsec = struct.unpack("<II", inner_header["time"])
                    messages.append(RawMessage(
                        conn_id=conn_id,
                        topic=connections[conn_id].topic if conn_id in connections else "",
                        bag_time_ns=sec * 1_000_000_000 + nsec,
                        data=inner_payload,
                    ))
        elif op == 0x07:  # top-level CONNECTION (not present in this bag)
            conn = _connection_from_record(header, payload)
            connections[conn.conn_id] = conn
    # Fill topics in case a connection record appeared after its first message.
    for message in messages:
        if not message.topic:
            message.topic = connections[message.conn_id].topic
    return Bag(path=path, file_size=len(data), connections=connections,
               messages=messages, chunk_count=chunk_count)


class _Reader:
    __slots__ = ("buf", "pos")

    def __init__(self, buf: bytes) -> None:
        self.buf = buf
        self.pos = 0

    def u32(self) -> int:
        value, = struct.unpack_from("<I", self.buf, self.pos)
        self.pos += 4
        return value

    def i32(self) -> int:
        value, = struct.unpack_from("<i", self.buf, self.pos)
        self.pos += 4
        return value

    def f32(self) -> float:
        value, = struct.unpack_from("<f", self.buf, self.pos)
        self.pos += 4
        return value

    def f64(self) -> float:
        value, = struct.unpack_from("<d", self.buf, self.pos)
        self.pos += 8
        return value

    def string(self) -> str:
        length = self.u32()
        value = self.buf[self.pos:self.pos + length].decode("utf-8")
        self.pos += length
        return value

    def f64s(self, count: int) -> tuple[float, ...]:
        values = struct.unpack_from(f"<{count}d", self.buf, self.pos)
        self.pos += 8 * count
        return values

    def header(self) -> dict[str, Any]:
        seq = self.u32()
        sec = self.u32()
        nsec = self.u32()
        frame_id = self.string()
        return {
            "seq": seq,
            "stamp_sec": sec,
            "stamp_nsec": nsec,
            "stamp_ns": sec * 1_000_000_000 + nsec,
            "frame_id": frame_id,
        }


def decode_scan(buf: bytes) -> dict[str, Any]:
    """sensor_msgs/LaserScan (ROS 1, little-endian)."""
    r = _Reader(buf)
    header = r.header()
    angle_min = r.f32()
    angle_max = r.f32()
    angle_increment = r.f32()
    time_increment = r.f32()
    scan_time = r.f32()
    range_min = r.f32()
    range_max = r.f32()
    n_ranges = r.u32()
    ranges = struct.unpack_from(f"<{n_ranges}f", buf, r.pos)
    r.pos += 4 * n_ranges
    n_intensities = r.u32()
    intensities = struct.unpack_from(f"<{n_intensities}f", buf, r.pos)
    r.pos += 4 * n_intensities
    if r.pos != len(buf):
        raise ValueError(f"LaserScan length mismatch {r.pos} != {len(buf)}")
    return {
        **header,
        "angle_min": angle_min,
        "angle_max": angle_max,
        "angle_increment": angle_increment,
        "time_increment": time_increment,
        "scan_time": scan_time,
        "range_min": range_min,
        "range_max": range_max,
        "ranges": ranges,
        "intensities": intensities,
    }


def decode_odom(buf: bytes) -> dict[str, Any]:
    """nav_msgs/Odometry (ROS 1, little-endian)."""
    r = _Reader(buf)
    header = r.header()
    child_frame_id = r.string()
    px, py, pz = r.f64(), r.f64(), r.f64()
    qx, qy, qz, qw = r.f64(), r.f64(), r.f64(), r.f64()
    pose_covariance = r.f64s(36)
    twist = r.f64s(6)  # linear xyz, angular xyz
    twist_covariance = r.f64s(36)
    if r.pos != len(buf):
        raise ValueError(f"Odometry length mismatch {r.pos} != {len(buf)}")
    return {
        **header,
        "child_frame_id": child_frame_id,
        "position": (px, py, pz),
        "orientation": (qx, qy, qz, qw),
        "pose_covariance": pose_covariance,
        "twist_linear": twist[:3],
        "twist_angular": twist[3:],
        "twist_covariance": twist_covariance,
    }


def decode_tf_message(buf: bytes) -> list[dict[str, Any]]:
    """tf2_msgs/TFMessage -> list of TransformStamped dictionaries."""
    r = _Reader(buf)
    count = r.u32()
    out: list[dict[str, Any]] = []
    for _ in range(count):
        header = r.header()
        child_frame_id = r.string()
        tx, ty, tz = r.f64(), r.f64(), r.f64()
        qx, qy, qz, qw = r.f64(), r.f64(), r.f64(), r.f64()
        out.append({
            **header,
            "child_frame_id": child_frame_id,
            "translation": (tx, ty, tz),
            "rotation": (qx, qy, qz, qw),
        })
    if r.pos != len(buf):
        raise ValueError(f"TFMessage length mismatch {r.pos} != {len(buf)}")
    return out


def finite(value: float) -> bool:
    return math.isfinite(value)
