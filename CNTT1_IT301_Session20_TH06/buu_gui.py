"""Tra số hiệu bưu gửi EMS của Bưu điện Việt Nam (VNPost): list xếp sẵn + tìm kiếm nhị phân và set; đo thời gian, bộ nhớ."""
from bisect import bisect_left
import random
import sys
import timeit


def make_codes():
    """Có sẵn. Dữ liệu mẫu: các số hiệu đang lưu kho, đã xếp tăng dần."""
    return ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN",
            "EE100200457VN", "EE100200493VN", "EE100200520VN"]


def check_code(text):
    """Số hiệu dạng EE + 9 chữ số + VN (không phân biệt hoa thường); trả chuỗi viết hoa."""
    text = text.strip().upper()
    if not (text.startswith("EE") and text.endswith("VN")):
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    num = text[2:-2]
    if not(num.isdigit()) or len(num)!=9:
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    return text


class Tracker:
    """Kho bưu gửi: codes là list luôn xếp tăng dần, code_set là set cùng nội dung (hai cấu trúc luôn khớp)."""

    def __init__(self, codes=()):
        self.codes = sorted(codes)
        self.code_set = set(self.codes)

    def has_list(self, code):
        """Có số hiệu trong list không: tìm vị trí bằng bisect rồi so một phần tử; không dùng in trên list."""
        code = check_code(code)
        idx = bisect_left(self.codes,code)
        return idx<len(self.codes) and self.codes[idx]==code

    def has_set(self, code):
        """Có số hiệu trong set không."""
        code = check_code(code)
        return code in self.code_set

    def add(self, text):
        """Nhận bưu gửi vào kho; trả (số hiệu, vị trí trong list)."""
        text = check_code(text)
        idx = bisect_left(self.codes,text)
        if idx==len(self.codes) or self.codes[idx]!=text:
            self.codes.insert(idx,text)
            self.code_set.add(text)
        else:
            raise ValueError(f"Số hiệu đã có: {text}")
        return (text,idx)


    def deliver(self, text):
        """Phát xong: bỏ số hiệu khỏi cả list và set; trả số hiệu."""
        text = check_code(text)
        idx = bisect_left(self.codes,text)
        if idx<len(self.codes) and self.codes[idx]==text:
            self.codes.pop(idx)
            self.code_set.remove(text)
        else:
            raise ValueError(f"Không có số hiệu: {text}")
        return text

    def batch(self, text):
        """Kiểm tra nhiều số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy); trả (list có, list không có) theo thứ tự nhập."""
        found = []
        miss = []
        text = text.replace(",", " ").split()
        if not text:
            raise ValueError("Chưa nhập số hiệu nào")
        for i in text:
            i = check_code(i)
            if self.has_list(i):
                found.append(i)
            else:
                miss.append(i)
        return (found,miss)



def benchmark(sizes=(100000, 200000, 400000), queries=20000):
    """Mỗi n một dòng (n, ms list nhị phân, ms set, KB list, KB set) cho cùng queries số hiệu ngẫu nhiên; hạt giống 20."""
    rows = []
    for i in sizes:
        rng = random.Random(20)
        lst = [f"EE{rng.randint(1,999999999):09d}VN" for j in range(i)]
        tracker = Tracker(lst)
        qury_code = [f"EE{rng.randint(1,999999999):09d}VN" for j in range(queries)]
        def runlst():
            for j in qury_code:
                idx = bisect_left(tracker.codes,j)
                data = idx<len(tracker.codes) and tracker.codes[idx]==j
        def runset():
            for j in qury_code:
                data = j in tracker.code_set
        mslst = round(timeit.timeit(runlst, number=1) * 1000,1)
        msset = round(timeit.timeit(runset, number=1) * 1000,1)
        kblst = round(sys.getsizeof(tracker.codes) / 1024)
        kbset = round(sys.getsizeof(tracker.code_set) / 1024)
        rows.append((i,mslst,msset,kblst,kbset))
    return rows
        

