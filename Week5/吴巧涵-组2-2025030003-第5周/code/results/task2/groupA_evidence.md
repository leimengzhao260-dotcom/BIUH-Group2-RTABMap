# Group A evidence: wall corner and scan check

- Evidence file: `imgs/groupA_corner_check.png`
- Frames: K006 (scan_seq 19070, t=13.824 s) and K007 (scan_seq 19082, t=15.022 s), bag-relative scan stamp time.
- Valid beams: K006 573/1000; K007 561/1000 (finite and in range). 
- Fitted wall angles: K006 86.18 deg; K007 86.72 deg.
- Corner in odom frame: K006 (-14.590, -8.111) m; K007 (-14.587, -8.070) m; difference 0.042 m.
- Judgment: the wall corner is observed in consecutive valid scans and the two odom-frame corner estimates agree within 0.042 m; the scans at this corner are usable for the Week5 processing chain.
