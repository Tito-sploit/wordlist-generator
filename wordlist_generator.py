#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مولّد قوائم كلمات المرور (Wordlist Generator)
---------------------------------------------
1) تُدخل الحروف والأرقام والرموز.
2) تُدخل الأطوال المطلوبة رقماً في كل سطر.
3) تُدخل 0 للانتهاء.
4) يُنشئ كل التوليفات الممكنة بكل الأطوال المطلوبة ويحفظها في ملف نصي.
"""

import itertools
import os
import shutil
import sys
import time

OUTPUT_DEFAULT = "wordlist.txt"
CHUNK_LINES = 50_000        # عدد الأسطر قبل الكتابة إلى القرص (لتوفير الذاكرة)
CONFIRM_OVER = 50_000_000   # إذا زاد المجموع عن هذا العدد نطلب تأكيداً
APPROX_RATE = 500_000       # تقدير تقريبي لسرعة التوليد (كلمة/ثانية)


def human_bytes(n):
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    f = float(n)
    i = 0
    while f >= 1024.0 and i < len(units) - 1:
        f /= 1024.0
        i += 1
    return ("%d B" % n) if i == 0 else ("%.2f %s" % (f, units[i]))


def human_count(n):
    return "{:,}".format(n)


def human_duration(sec):
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if h:
        return "%d ساعة و%d دقيقة" % (h, m)
    if m:
        return "%d دقيقة و%d ثانية" % (m, s)
    return "%d ثانية" % s


def read_charset():
    print("=" * 57)
    print("            مولّد قوائم كلمات المرور")
    print("=" * 57)
    print("أدخل الحروف والأرقام والرموز، وكل ما تكتبه سيُستخدم حرفياً.")
    print("مثال: abcABC123!@#$")
    sys.stdout.write("المجموعة> ")
    sys.stdout.flush()

    line = sys.stdin.readline()
    if not line:
        return ""
    line = line.rstrip("\n").rstrip("\r")

    # إزالة التكرار مع الحفاظ على الترتيب
    seen = set()
    out = []
    for ch in line:
        if ch not in seen:
            seen.add(ch)
            out.append(ch)
    return "".join(out)


def read_lengths():
    print("\nأدخل الأطوال، رقماً في كل سطر. أدخل 0 للانتهاء والبدء بالتوليد:")
    lengths = []
    seen = set()
    while True:
        sys.stdout.write("الطول> ")
        sys.stdout.flush()
        line = sys.stdin.readline()
        if not line:              # Ctrl-D
            break
        raw = line.strip()
        if raw == "":
            continue
        try:
            n = int(raw, 10)
        except ValueError:
            print("  ! أدخل رقماً صحيحاً فقط")
            continue
        if n == 0:
            break
        if n < 1:
            print("  ! الطول يجب أن يكون 1 أو أكثر (0 للإنهاء)")
            continue
        if n in seen:
            print("  (الطول %d مسجّل مسبقاً، تم تجاهله)" % n)
            continue
        seen.add(n)
        lengths.append(n)
    return lengths


def generate(charset, lengths, path):
    k = len(charset)
    total_all = sum(k ** L for L in lengths)
    done = 0
    t0 = time.time()
    last_report = t0
    interrupted = False

    try:
        f = open(path, "w", encoding="utf-8", newline="\n", buffering=1 << 20)
    except OSError as exc:
        print("\n! تعذّر إنشاء الملف: %s" % exc)
        return False

    buf = []
    try:
        for L in lengths:
            total_L = k ** L
            print("\n[الطول %d] %s توليفة ..." % (L, human_count(total_L)), flush=True)

            for combo in itertools.product(charset, repeat=L):
                buf.append("".join(combo))
                done += 1

                if len(buf) >= CHUNK_LINES:
                    f.write("\n".join(buf))
                    f.write("\n")
                    buf.clear()

                    now = time.time()
                    if now - last_report >= 0.5:
                        pct = 100.0 * done / total_all
                        rate = done / max(now - t0, 1e-9)
                        sys.stdout.write(
                            "\r  %s / %s  (%5.2f%%)  %s كلمة/ث  %.0f ث   "
                            % (human_count(done), human_count(total_all), pct,
                               human_count(int(rate)), now - t0)
                        )
                        sys.stdout.flush()
                        last_report = now

            # إفراغ ما تبقّى من هذا الطول
            if buf:
                f.write("\n".join(buf))
                f.write("\n")
                buf.clear()

    except KeyboardInterrupt:
        interrupted = True
        if buf:
            try:
                f.write("\n".join(buf))
                f.write("\n")
            except OSError:
                pass
            buf.clear()
    finally:
        try:
            f.close()
        except OSError:
            pass

    print("\r" + " " * 72 + "\r", end="")
    elapsed = time.time() - t0

    if interrupted:
        print("! تم الإيقاف يدوياً (Ctrl-C). الملف يحتوي على الجزء المكتمل فقط.")
    print("تمّت كتابة %s سطراً في %s." % (human_count(done), human_duration(elapsed)))
    print("الملف: %s (%s)" % (os.path.abspath(path), human_bytes(os.path.getsize(path))))
    return True


def main():
    charset = read_charset()
    if not charset:
        print("\n! لم تُدخل أي محرف. انتهى.")
        return 1
    k = len(charset)

    lengths = read_lengths()
    if not lengths:
        print("\n! لم تُدخل أي طول. انتهى.")
        return 1

    totals = [k ** L for L in lengths]
    total_all = sum(totals)
    avg_bytes = sum(len(ch.encode("utf-8")) for ch in charset) / float(k)
    est_bytes = int(sum(t * (L * avg_bytes + 1) for t, L in zip(totals, lengths)))

    print("\n" + "=" * 57)
    print("المجموعة   : %s" % charset)
    print("عدد المحارف: %d" % k)
    for L, t in zip(lengths, totals):
        print("  الطول %-3d : %s كلمة" % (L, human_count(t)))
    print("المجموع    : %s كلمة (حجم تقديري %s)"
          % (human_count(total_all), human_bytes(est_bytes)))
    print("=" * 57)

    try:
        free = shutil.disk_usage(os.getcwd()).free
        if free < est_bytes * 1.05:
            print("! تنبيه: المساحة الحرة (%s) قد لا تكفي." % human_bytes(free))
    except OSError:
        pass

    if total_all > CONFIRM_OVER:
        approx = total_all / float(APPROX_RATE)
        print("! عملية كبيرة: قد يستغرق التوليد نحو %s." % human_duration(approx))
        sys.stdout.write("المتابعة؟ [Y/n] ")
        sys.stdout.flush()
        ans = sys.stdin.readline().strip().lower()
        if ans in ("n", "no", "لا"):
            print("أُلغي.")
            return 0

    sys.stdout.write("اسم ملف الخروج [%s]: " % OUTPUT_DEFAULT)
    sys.stdout.flush()
    name = sys.stdin.readline().strip()
    if not name:
        name = OUTPUT_DEFAULT

    print("")
    return 0 if generate(charset, lengths, name) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nأُلغي.")
        sys.exit(130)
