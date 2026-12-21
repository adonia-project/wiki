import re
text = open(r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Prefectures of Okaiken.mediawiki", encoding="utf-8").read()
chunks = text.split("|-")
tot25 = tot20 = 0
n = 0
for ch in chunks:
    nums = re.findall(r'align="right"[^|]*\| *([\d,]+(?:\.\d+)?)', ch)
    if len(nums) >= 5 and "bgcolor" in ch:  # prefecture data rows only
        p25 = float(nums[0].replace(",", "")); p20 = float(nums[1].replace(",", ""))
        tot25 += p25; tot20 += p20; n += 1
print("prefecture rows:", n)
print("sum 2025:", format(tot25, ",.0f"))
print("sum 2020:", format(tot20, ",.0f"))
