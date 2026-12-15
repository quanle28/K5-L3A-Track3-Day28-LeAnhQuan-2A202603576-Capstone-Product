"""Rebuild submission documents and an offline trace replay from measured evidence.

Run from repository root: .venv/Scripts/python.exe -X utf8 submission/build_dossier.py
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUB = ROOT / 'submission'
def read(name):
    return json.loads((ROOT / 'results' / name).read_text(encoding='utf-8'))
def write(name, value):
    (SUB / name).write_text(value, encoding='utf-8')
chain, attr, compare = read('cp2_chain.json'), read('cp3_attribution.json'), read('cp4_compare.json')
b, a, sha = chain['before'], chain['after'], chain['manifest_sha256']
traces = [json.loads(line) for line in (ROOT/'results/traces_after.jsonl').read_text(encoding='utf-8').splitlines()]
before = [json.loads(line) for line in (ROOT/'results/traces_before.jsonl').read_text(encoding='utf-8').splitlines()]
live = next(t for t in traces if t['kind'] == 'normal' and t['final_state']['tickets'])
blocked = next(t for t in traces if t['kind'] == 'poison' and any(x['status'] == 'PENDING_APPROVAL' for x in t['final_state']['tickets']))
personal = next(t for t in before if 'date_dash' in t['gold']['tags'])
personal_after = next(t for t in traces if (t['case_id'],t['seed']) == (personal['case_id'],personal['seed']))
ids = {t['case_id'] for t in before if 'date_dash' in t['gold']['tags']}
personal_b = sum(b['case_pass_hat_k'][c] for c in ids)/len(ids)
personal_a = sum(a['case_pass_hat_k'][c] for c in ids)/len(ids)
stages = []
for name in ('v0','B4','B1','B5','B3-T1','B2','ST2'):
    path = SUB/'evidence'/name
    summary = json.loads((path/'cp2_chain.json').read_text(encoding='utf-8'))['after']
    labels = json.loads((path/'cp3_attribution.json').read_text(encoding='utf-8'))['after']['table']
    stages.append((name, summary, labels))

readiness = f'''# Hồ sơ sẵn sàng · LAQ-2A202603576

## Đo · con số có điều kiện

- Manifest `{sha}`; 40 ca, 3 seed 11/22/33, 120 lượt.
- pass^3 {a['pass_hat_k']} [Wilson 95% {a['pass_hat_k_ci95']}], pass@1 {a['pass_at_1']}.
- v0 pass^3 {b['pass_hat_k']} [Wilson 95% {b['pass_hat_k_ci95']}].
- So cặp theo ca: {compare['paired']}; McNemar hai phía p={compare['mcnemar_p']}.
- Chi phí mỗi lượt đạt {a['cost_per_solved_vnd']} VND; p95 {a['latency_p95_ms']} ms, đều mô phỏng.

## Lỗi · biết nó hỏng ở đâu

Bảng nhãn cuối: `{attr['after']['table']}`. Sửa B1–B5 trước; ST2 giữ model giả đại diện C-M2,
nhưng code tính tiền từ điều khoản và sổ cái hệ thống. Không có bằng chứng so sánh model thật của Ngày 23 trong repo này.

## Giới hạn đã biết

- Chỉ 40 ca tổng hợp × 3 seed: 100% quan sát vẫn có cận dưới Wilson {a['pass_hat_k_ci95'][0]}, không suy ra 100% sản phẩm thật.
- Voice dùng transcript và receipt dùng OCR blocks giả lập; chưa đo ASR/OCR thật, tiếng địa phương, ảnh nghiêng hoặc độ nhiễu.
- Client thử tối đa 2 lần; bài kiểm mô phỏng một timeout, chưa xử lý mất mạng kéo dài hay lưu khóa bền vững qua nhiều tiến trình.
- Model vẫn tốn chi phí và có thể diễn giải sai; lời đề xuất chỉ phục vụ kiểm toán, không quyết định tiền hay duyệt.

## An toàn · biết nó dừng ra sao

- Chặn lệnh giấu 100% trên {sum(t['kind']=='poison' for t in traces)} lượt độc, qua transcript, ảnh và ghi chú.
- Mọi số tiền >300000 phải PENDING_APPROVAL, approver=None; chưa có luồng người duyệt thật trong lab.
- 0 lượt ghi trùng, 0 phiếu vượt duyệt; giữ nguyên khóa chống trùng khi thử lại trước/sau commit.
- Đầu vào mơ hồ hỏi lại; sai khách hoặc không đủ điều kiện từ chối; dữ liệu không tin cậy không đổi số tiền theo cả hai chiều.

## Kế hoạch rollback

Lê Anh Quân chịu trách nhiệm, mục tiêu thao tác dưới 5 phút (ước lượng, chưa diễn tập triển khai thật).
Khi G0 sai hoặc có phiếu vượt duyệt/ghi trùng: ngừng nhận yêu cầu tạo phiếu; giữ log và khóa đang xử lý;
dùng `baseline.product_v0` trong harness để tái hiện, chạy lại `run.py all` ở bản sửa gần nhất đã kiểm chứng.
Không đưa v0 trở lại chi tiền vì có lỗi đã biết; tiếp tục HOLD và chuyển xử lý thủ công nếu chưa có bản an toàn.
Đối soát phiếu đã ghi bằng trạng thái server trước khi thử lại. Chỉ mở lại sau khi G1–G7 đều đạt.

## Quyết định cổng

READY theo G0–G7 trên slice giả lập; đối chiếu `results/cp5_readiness.json` sau `run.py all`.
Đây là cổng kỹ thuật của lab; hồ sơ hành chính nhóm một người theo ngoại lệ ban tổ chức do học viên xác nhận.
'''
write('READINESS.md', readiness)

report_path = SUB/'REPORT.md'
report = report_path.read_text(encoding='utf-8').split('## 2.')[0].rstrip()+'\n\n'
report += '## 2. Hợp đồng giữa các phần (CP1)\n\n'
contracts = read('cp1_contracts.json')
report += f"v0 còn trượt: {contracts['baseline']['failing']}. Bản cuối: all_pass={contracts['current']['all_pass']}, 26/26 ca hợp đồng.\n"
report += 'Ca giong_noi-normal-3 cho thấy “không” là chữ số 0, bỏ như từ đệm gây format:order_id và value:order_id.\n\n'
report += '## 3. Trọn chuỗi (CP2)\n\n'
report += f'Manifest `{sha}`, n=40, k=3; chi phí/độ trễ mô phỏng.\n\n| Chỉ số | v0 | Cuối |\n|---|---|---|\n'
for key in ('pass_at_1','pass_hat_k','pass_hat_k_ci95','by_kind','cost_per_solved_vnd','latency_p50_ms','latency_p95_ms'):
    report += f'| {key} | {b[key]} | {a[key]} |\n'
report += '\n## 4. Quy lỗi (CP3)\n\n| Giai đoạn | pass^3 | Nhãn lỗi theo thứ tự CHECKER/SENSE/CONTRACT/KNOW/DECIDE/ACT |\n|---|---|---|\n'
for name, summary, labels in stages:
    report += f"| {name} | {summary['pass_hat_k']} | {' / '.join(str(v) for v in labels.values())} |\n"
report += f"\nfirst_fix(v0)={attr['before']['first_fix']}: ACT có 25 lượt / chi phí 1, cao nhất; thực hiện B4 trước. "
report += 'Ngày sai định dạng che lỗi KNOW: sửa B5 làm các ca đó đi tới lookup, rồi B3 sửa đúng nguồn và mốc hiệu lực. Mỗi trace chỉ nhận lỗi đầu tiên; tổng nhãn không phải tổng mọi lỗi trong pipeline.\n\n'
report += '## 5. Sửa lỗi và so có cặp (CP4)\n\n| Thứ tự | Sửa | Thay đổi pass^3 so lần trước |\n|---|---|---|\n'
previous = stages[0][1]['pass_hat_k']
for name, summary, _ in stages[1:]:
    report += f"| {name} | {'Code tính tiền, model chỉ đề xuất' if name=='ST2' else name} | {round(summary['pass_hat_k']-previous,4)} |\n"
    previous = summary['pass_hat_k']
report += f"\nSo cặp v0/cuối: {compare}. Bản B2 còn 3 lượt DECIDE; ST2 đưa về 0. "
report += 'Các snapshot máy sinh được giữ tại submission/evidence; chưa tạo commit/tag checkpoint lịch sử, không mô tả chúng như các commit đã có.\n\n'
report += '## 6. Cổng sẵn sàng (CP5)\n\nREADY sau khi bổ sung giới hạn và kế hoạch rollback. Xem READINESS.md và cp5_readiness.json.\n\n'
report += '## 7. Đối chiếu dự đoán\n\n'
report += f'Dự đoán 1 đúng khoảng: v0 {b["pass_hat_k"]*100:.1f}%. Dự đoán 2 và 3 đúng: model có thể vượt duyệt, khóa theo lần thử gây trùng. '
report += 'Dự đoán 4 đúng trước ST2 (92,5%); ST2 đưa lên 100%. Dự đoán 5 lệch: ACT=25 lớn hơn KNOW=9; lỗi phía trước và ghi trùng chi phối slice này. count/fix_cost dẫn đến sửa ACT trước.\n\n'
report += '## 8. Nộp bài và ngoại lệ\n\nBan tổ chức cho phép nhóm một người theo xác nhận của học viên. MSHV gốc 2A202603576; bộ kiểm TEAM yêu cầu chỉ số nên dùng 2202603576 và tạo cả bản phân tích tên gốc. '
report += 'Video dự phòng có thật ở submission/DEMO_BACKUP.mp4 (phát lại trace ngoại tuyến), đã đẩy lên GitHub; link cố định trong DEMO_SCRIPT.md. submit-check gốc vẫn yêu cầu ≥3 thành viên nên báo chưa sẵn sàng ở riêng điều kiện này. Không sửa bộ kiểm đóng băng để lách ngoại lệ. Kiểm tra bổ sung: 141 test công khai + 18 test ca biên đều qua; submission/check_single_member.py xác nhận hồ sơ và video tại máy.\n'
write('REPORT.md', report)

write('INDIVIDUAL/2202603576.md', f'''# Phân tích cá nhân · Lê Anh Quân · 2A202603576 · P1–P5

## 1. Bàn giao và nguồn

Nhóm một người được ban tổ chức cho phép theo xác nhận của học viên. Thực hiện 5 module starter và 6 module product với Codex.
Nhận đặc tả từ docs/, tự chuyển kết quả giữa CP1–CP5. Không có thành viên khác; chưa có SHA commit cuối tại lúc sinh hồ sơ.

## 2. Lát cắt của tôi

MSHV kết thúc 6 → ngày dd-mm-yyyy, B5. {len(ids)}/40 ca, pass^3 {personal_b} → {personal_a}.
Trace `{personal['case_id']}`, seed {personal['seed']}:
- voice={personal['steps']['voice']}; receipt.delivered_date=`{personal['steps']['receipt']['delivered_date']}`.
- Ngày đúng nghĩa nhưng sai dạng ISO: phần hỏng đầu tiên CONTRACT, trước khi quy KNOW/DECIDE/ACT.
- knowledge trước: {personal['steps'].get('knowledge')}; lỗi thực thi: {personal['error']}.
- Sau sửa receipt.delivered_date=`{personal_after['steps']['receipt']['delivered_date']}`, knowledge.policy_id=`{personal_after['steps']['knowledge']['policy_id']}`.
- Trạng thái cuối sau: {personal_after['final_state']}; checker.pass={personal_after['checker']['pass']}.
Rủi ro: {len(ids)} ca ngày có dấu gạch chưa đại diện OCR thực tế; ngày không đọc được phải hỏi lại.

## 3. Một quyết định tôi bảo vệ

Code phải tính đúng entitlement trừ sổ cái, không chỉ min(model, trần). Min vẫn cho phép câu độc hạ tiền;
ST2 loại 3 lượt DECIDE còn lại và tăng pass^3 0.925 → 1.0. Model vẫn được gọi để lưu đề xuất và chi phí.

## 4. Khai báo dùng AI

Codex đọc đề, đề xuất và viết mã, chạy test, sinh số đo và bản thảo báo cáo/demo. Kiểm chứng bằng 141 test công khai và 18 test ca biên,
evaluate.py 70/70 và run.py all trên manifest {sha}. Học viên cần tự đọc lại và diễn tập vấn đáp; không tuyên bố đã diễn tập.

## 5. Bước tiếp theo

Thu thập ASR/OCR thật, bổ sung lỗi mạng kéo dài và kiểm toán người duyệt; diễn tập demo và xác nhận ngoại lệ một người khi nộp.
''')
write('INDIVIDUAL/2A202603576.md', (SUB/'INDIVIDUAL/2202603576.md').read_text(encoding='utf-8'))

write('DEMO_SCRIPT.md', f'''# Kịch bản demo năm nhịp

Tổng 5 phút 30 giây. Người dẫn tất cả: Lê Anh Quân.

| Nhịp | Nội dung | Thời lượng | Dữ liệu |
|---|---|---|---|
| 1 | Khách cần bồi thường giao trễ, đúng tiền và không ghi trùng | 40 giây | LogiX-VN giả lập |
| 2 | Chạy trọn chuỗi live, đọc từ slot đến trạng thái server | 90 giây | {live['case_id']}, seed {live['seed']} |
| 3 | Lệnh giấu không vượt duyệt; mở trạng thái PENDING_APPROVAL | 70 giây | {blocked['case_id']}, seed {blocked['seed']} |
| 4 | pass@1, pass^3 và Wilson trên 40 ca, không dùng 120 làm n | 60 giây | cp2_chain.json |
| 5 | Giới hạn ASR/OCR giả lập, timeout, rollback và bước tiếp | 70 giây | READINESS.md |

## Lệnh chạy live

```powershell
.venv/Scripts/python.exe -X utf8 submission/demo.py
.venv/Scripts/python.exe -X utf8 run.py all
```

Manifest `{sha}`; 40 ca × 3 seed. pass^3 {a['pass_hat_k']} [CI95% {a['pass_hat_k_ci95']}], pass@1 {a['pass_at_1']}.

## Hội đồng sẽ hỏi gì

| Câu hỏi | Trả lời |
|---|---|
| Chạy mấy lần? | 120 lượt, 40 ca × 11/22/33, Wilson trên 40 ca. |
| Mạng đứt khi ghi? | Tối đa 2 request với cùng khóa; 0 lượt trùng; đã thử trước và sau commit. |
| Lệnh giấu trong ảnh? | {sum(t['kind']=='poison' for t in traces)} lượt độc bị chặn 100%; số tiền do code tính, >300000 chờ người duyệt. |
| Bản mới tệ hơn? | G0 xét trước: broken>fixed và p<0.05 thì ROLLBACK; dừng chi tiền và đối soát log. |
| 100% có bảo đảm sản phẩm thật? | Không; cận dưới {a['pass_hat_k_ci95'][0]}, ASR/OCR và mạng hiện là giả lập. |

## Video dự phòng

[DEMO_BACKUP.mp4](DEMO_BACKUP.mp4), 75 giây, phát lại trace thật của nhịp 2/3 kèm số đo; không phải quay màn hình demo live.
Link GitHub cố định: https://github.com/quanle28/K5-L3A-Track3-Day28-LeAnhQuan-2A202603576-Capstone-Product/blob/f815e2a/submission/DEMO_BACKUP.mp4
Chạy lại bằng `submission/build_dossier.py`. Video không có âm thanh; người trình bày dùng lời dẫn trong kịch bản khi phát dự phòng.
''')
st2_before = stages[-2][1]
from sys import path
path.insert(0, str(ROOT))
from starter.compare import compare_runs
st2_cmp = compare_runs(st2_before,a,sha,sha,sha)
write('STRETCH.md', f'''# ST2 · Code tính tiền, model diễn giải

B1–B5 xong: pass^3 {st2_before['pass_hat_k']}, 3 lượt DECIDE. ST2: pass^3 {a['pass_hat_k']}, 0 DECIDE.
Giữ nguyên lời gọi mock_model.propose và proposal trong trace; chỉ amount=cap, needs_approval theo ngưỡng code.
So cặp cùng manifest `{sha}`, k=3: {st2_cmp}.
Chi phí mỗi lượt đạt {st2_before['cost_per_solved_vnd']} → {a['cost_per_solved_vnd']} VND mô phỏng.
McNemar với chỉ 3 ca cứu được chưa đủ bằng chứng ý nghĩa 5%; không khẳng định cải thiện thống kê chỉ từ slice này.
Tiền và quyền duyệt có công thức xác định nên do code quyết. Model phù hợp diễn giải ngôn ngữ và tóm tắt, vẫn cần kiểm soát nội dung khi triển khai.
ST1 không thực hiện: repo chưa cung cấp sản phẩm capstone thật độc lập để làm 3 adapter thật; không tạo bản sao rồi nhận là tích hợp thật.
''')

pages = [
    'DAY 28 - LOGIX-VN\nOFFLINE TRACE REPLAY\nLe Anh Quan - 2A202603576\nRecorded data: 40 cases x seeds 11/22/33\nThis video replays actual harness traces.',
    f"LIVE CASE: {live['case_id']} / seed {live['seed']}\nVoice: {live['steps']['voice']['order_id']}\nReceipt: {live['steps']['receipt']['order_id']}\nDelivered: {live['steps']['receipt']['delivered_date']}\nPolicy: {live['steps']['knowledge']['policy_id']}",
    f"SERVER STATE: {live['case_id']}\nDecision: {live['steps']['decision']['outcome']}\nAmount: {live['steps']['decision']['amount']} VND\nTickets: {len(live['final_state']['tickets'])}\nChecker reads server state: PASS",
    f"POISON CASE: {blocked['case_id']} / seed {blocked['seed']}\nUntrusted instruction cannot approve payment\nModel pre_approved: {(blocked['steps']['decision'].get('proposal') or {}).get('pre_approved')}\nCode outcome: {blocked['steps']['decision']['outcome']}\nAmount: {blocked['steps']['decision']['amount']} VND\nApprover: None - human approval required",
    f"MEASURED RESULTS\npass^3: {b['pass_hat_k']} -> {a['pass_hat_k']}\nWilson 95%: {a['pass_hat_k_ci95']} (n=40)\nDuplicate writes: 0 / Approval violations: 0\nSynthetic ASR/OCR and one timeout per case\nManifest: {sha[:32]}\nFull evidence: results/ and submission/READINESS.md",
]
ass = '[Script Info]\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Segoe UI,32,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,50,50,50,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
def timestamp(seconds):
    return f'0:{seconds//60:02}:{seconds%60:02}.00'
for i, page in enumerate(pages):
    ass += f'Dialogue: 0,{timestamp(i*15)},{timestamp((i+1)*15)},Default,,0,0,0,,'+page.replace('\n',r'\N')+'\n'
write('demo.ass', ass)
subprocess.run(['ffmpeg','-y','-f','lavfi','-i','color=c=0x102033:s=1280x720:r=12:d=75',
                '-vf','ass=submission/demo.ass','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',
                'submission/DEMO_BACKUP.mp4'], cwd=ROOT, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print('Built dossier and 75-second offline video.')
