import math

# 单独构造一个理论位移为0.30米的测试
distance = math.hypot(0.7 - 0.4, 0)
threshold = 0.30

before = distance >= threshold

after = before or math.isclose(
    distance, threshold, rel_tol=0, abs_tol=1e-9
)

print("Actual distance:", distance)
print("Before adjustment:", before)
print("After adjustment:", after)