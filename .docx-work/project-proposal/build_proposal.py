from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree

REFERENCE = Path(r"F:\Dowload\PROJECT_PROPOSAL.docx")
OUTPUT = Path(r"F:\IT-HelpDeskManagement\outputs\PROJECT_PROPOSAL_IT_HELPDESK.docx")

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
qn = lambda tag: f"{{{W}}}{tag}"


paragraph_text = {
    0: "PROJECT PROPOSAL",
    1: "Hệ thống Quản lý Yêu cầu Hỗ trợ Công nghệ Thông tin",
    2: "1. Thông tin chung",
    3: "Tên đề tài: Xây dựng Hệ thống Quản lý Yêu cầu Hỗ trợ Công nghệ Thông tin trong Doanh nghiệp",
    4: "Nhóm sinh viên:",
    5: "[Họ và tên sinh viên 1] - [MSSV]",
    6: "[Họ và tên sinh viên 2] - [MSSV]",
    7: "[Họ và tên sinh viên 3] - [MSSV]",
    8: "Giảng viên hướng dẫn: [Họ và tên giảng viên]",
    9: "2. Problem Statement (Bài toán)",
    10: "Vấn đề hiện tại:",
    11: "Yêu cầu hỗ trợ CNTT trong doanh nghiệp thường được gửi qua điện thoại, email hoặc nhóm chat, khiến thông tin phân tán và dễ bị bỏ sót hoặc xử lý trùng lặp.",
    12: "Nhân viên không biết ai đang phụ trách và yêu cầu đã được xử lý đến đâu; kỹ thuật viên khó theo dõi khối lượng công việc và mức độ ưu tiên.",
    13: "Quy trình thiếu lịch sử phân công, thay đổi trạng thái và trao đổi tập trung, nên khó truy vết khi sự cố lặp lại hoặc khi cần đánh giá trách nhiệm.",
    14: "Người quản lý thiếu số liệu về thời gian phản hồi, thời gian hoàn thành, ticket quá hạn và hiệu suất hỗ trợ để cải thiện chất lượng dịch vụ.",
    15: "Giải pháp đề xuất:",
    16: "Xây dựng một hệ thống Helpdesk tập trung với ba vai trò Nhân viên, Kỹ thuật viên và Quản trị viên. Mỗi yêu cầu được chuẩn hóa thành ticket, được phân loại, ưu tiên, phân công, cập nhật trạng thái, trao đổi và lưu lịch sử từ lúc tạo đến khi đóng; dashboard cung cấp số liệu phục vụ theo dõi và điều phối.",
    17: "3. Stakeholders",
    18: "4. Mục tiêu hệ thống (Objectives)",
    19: "Xây dựng hệ thống giúp:",
    20: "Tập trung hóa việc tiếp nhận và quản lý yêu cầu CNTT, bảo đảm mỗi ticket có người phụ trách, trạng thái, mức ưu tiên và lịch sử xử lý rõ ràng.",
    21: "Chuẩn hóa quy trình tạo, phân công, xử lý, phản hồi, hoàn tất và đóng ticket theo quyền của từng vai trò.",
    22: "Cung cấp khả năng tìm kiếm, lọc, phân trang và dashboard để người dùng theo dõi tiến độ, còn quản trị viên đánh giá hiệu quả hỗ trợ.",
    23: "",
    24: "",
    25: "5. Phạm vi hệ thống (Scope)",
    26: "In-Scope",
    27: "Đăng nhập, làm mới phiên, đăng xuất, đổi mật khẩu và phân quyền theo ba vai trò.",
    28: "Quản lý người dùng, vai trò, phòng ban và danh mục yêu cầu hỗ trợ.",
    29: "Tạo ticket; xem danh sách, tìm kiếm, lọc, sắp xếp, phân trang và xem chi tiết ticket theo phạm vi quyền.",
    30: "Phân công kỹ thuật viên; cập nhật mức ưu tiên, hạn xử lý và trạng thái theo vòng đời ticket.",
    31: "Bình luận công khai, ghi chú nội bộ cho bộ phận IT và lưu lịch sử mọi thay đổi quan trọng.",
    32: "Dashboard theo vai trò với số liệu theo trạng thái, danh mục, mức ưu tiên, kỹ thuật viên và ticket quá hạn.",
    33: "REST API dùng JSON, validation thống nhất, mã lỗi rõ ràng và tài liệu OpenAPI/Swagger.",
    34: "Giao diện React responsive cho desktop, tablet và trình duyệt điện thoại, có loading, empty, success và error state.",
    35: "Out-of-Scope",
    36: "Ứng dụng di động native riêng cho Android hoặc iOS.",
    37: "Chat trực tiếp, gọi thoại, gọi video hoặc điều khiển máy tính từ xa trong hệ thống.",
    38: "AI tự động chẩn đoán, trả lời hoặc phân công ticket theo mô hình học máy.",
    39: "Tích hợp sâu với ERP, HRM, SSO, email/SMS và cơ chế SLA nhiều tầng có workflow tùy biến trong phiên bản MVP.",
    40: "6. Mô tả hệ thống đề xuất (Solution Overview)",
    41: "Hệ thống sẽ:",
    42: "Xây dựng dưới dạng Web App theo kiến trúc Client-Server: Laravel 12 cung cấp REST API, ReactJS và Vite cung cấp SPA độc lập. Bộ khung hai ứng dụng và migration các bảng cốt lõi đã được khởi tạo trên PostgreSQL.",
    43: "Cho phép:",
    44: "Nhân viên: tạo yêu cầu, theo dõi ticket của mình, bổ sung phản hồi và xác nhận kết quả xử lý.",
    45: "Kỹ thuật viên: tiếp nhận ticket, cập nhật trạng thái, trao đổi, ghi chú nội bộ và quản lý công việc được giao.",
    46: "Quản trị viên: quản lý toàn bộ ticket, người dùng, vai trò, phòng ban, danh mục và báo cáo vận hành.",
    47: "7. Kiến trúc dự kiến (Proposed Architecture)",
    48: "Lựa chọn: Client-Server tách biệt với Laravel REST API và React Single Page Application.",
    49: "Mô tả: Hệ thống chia trách nhiệm rõ ràng giữa giao diện, API, nghiệp vụ và dữ liệu; mọi quyền truy cập tài nguyên được kiểm tra ở backend:",
    50: "React SPA: quản lý route, trạng thái đăng nhập, form, bảng dữ liệu và trải nghiệm theo vai trò.",
    51: "Laravel API: Controller điều phối request; Form Request validation; API Resource chuẩn hóa JSON; Policy/Gate kiểm tra quyền.",
    52: "Eloquent ORM và PostgreSQL: quản lý quan hệ giữa phòng ban, người dùng, vai trò, danh mục, ticket, bình luận, lịch sử và refresh token.",
    53: "JWT access/refresh token bảo vệ phiên; client trao đổi với API qua HTTPS và xử lý lỗi, lọc, sắp xếp, phân trang theo hợp đồng thống nhất.",
    54: "",
    55: "",
    56: "",
    57: "",
    58: "",
    59: "",
    60: "",
    61: "",
    62: "",
    63: "",
    64: "8. Công nghệ dự kiến (Tech Stack)",
    65: "9. Danh sách chức năng chính (Core Features)",
    66: "Đăng nhập, refresh token, đăng xuất, đổi mật khẩu, cập nhật hồ sơ và bảo vệ route theo vai trò.",
    67: "Quản trị người dùng, gán vai trò, khóa/mở tài khoản; CRUD phòng ban và danh mục.",
    68: "Tạo, xem, cập nhật, tìm kiếm, lọc, sắp xếp và phân trang ticket theo phạm vi quyền.",
    69: "Phân công hoặc chuyển giao kỹ thuật viên; quản lý mức ưu tiên, hạn xử lý và chuyển trạng thái hợp lệ.",
    70: "Bình luận công khai, ghi chú nội bộ và lịch sử thay đổi đầy đủ cho từng ticket.",
    71: "Dashboard cá nhân, hàng đợi kỹ thuật viên và báo cáo tổng quan dành cho quản trị viên.",
    72: "API response, validation và lỗi thống nhất; tài liệu OpenAPI/Swagger phục vụ tích hợp frontend.",
    73: "Bảo mật bằng JWT, hash refresh token, Laravel Policy/Gate, CORS, validation và thu hồi phiên.",
    74: "Giao diện React responsive với trạng thái loading, rỗng, thành công, lỗi và thông báo thao tác rõ ràng.",
    75: "10. Kế hoạch phát triển (16 tuần)",
    76: "Kế hoạch gồm 8 sprint, ưu tiên hoàn thiện luồng ticket end-to-end trước các chức năng mở rộng.",
    77: "11. Kết quả dự kiến",
    78: "Hệ thống chạy được:",
    79: "Web App Helpdesk với ba vai trò Nhân viên, Kỹ thuật viên và Quản trị viên; hoàn chỉnh các module người dùng, phòng ban, danh mục, ticket, bình luận và lịch sử.",
    80: "Luồng từ tạo ticket, phân công, xử lý, phản hồi, hoàn tất đến đóng ticket hoạt động xuyên suốt giữa React SPA, Laravel API và PostgreSQL.",
    81: "Có:",
    82: "Sơ đồ Use Case, ERD hoặc Class Diagram; đặc tả API OpenAPI/Swagger và tài liệu hướng dẫn cài đặt, chạy thử.",
    83: "Mã nguồn backend và frontend quản lý trên GitHub, kèm migration, dữ liệu mẫu và kiểm thử cho các luồng quan trọng.",
    84: "Bản demo responsive có dashboard và kịch bản trình bày đầy đủ vòng đời ticket trên môi trường triển khai.",
}

tables = [
    [
        ["Vai trò", "Mô tả", "Mục tiêu"],
        ["Nhân viên (Employee)", "Người gửi yêu cầu hỗ trợ CNTT và theo dõi kết quả xử lý", "Tạo ticket thuận tiện, biết người phụ trách và tiến độ xử lý"],
        ["Kỹ thuật viên (Technician)", "Người tiếp nhận, xử lý và trao đổi với người gửi yêu cầu", "Quản lý công việc được giao, ưu tiên đúng và xử lý đúng quy trình"],
        ["Quản trị viên (Admin)", "Người quản trị dữ liệu, phân quyền và điều phối hoạt động Helpdesk", "Kiểm soát vận hành, theo dõi số liệu và cải thiện chất lượng hỗ trợ"],
    ],
    [
        ["Thành phần", "Công nghệ"],
        ["Backend Framework", "PHP 8.2 + Laravel 12"],
        ["Frontend", "ReactJS 19 + Vite 8"],
        ["Giao diện", "CSS3 responsive, component-based UI"],
        ["Database", "PostgreSQL"],
        ["ORM", "Laravel Eloquent ORM"],
        ["Authentication / Authorization", "JWT access/refresh token + Laravel Policy/Gate"],
        ["API / Documentation", "REST, JSON, OpenAPI/Swagger"],
        ["Cache / Queue", "Laravel Cache và Queue"],
        ["Container", "Docker / Docker Compose (dự kiến)"],
        ["CI/CD", "GitHub Actions (dự kiến)"],
        ["Triển khai", "Môi trường cloud hỗ trợ container (dự kiến)"],
        ["Quản lý mã nguồn", "Git / GitHub"],
        ["Tools", "Composer, npm, Postman, PHPUnit, Oxlint"],
    ],
    [
        ["Sprint", "Tuần", "Epic / Công việc chính", "Nội dung tiêu biểu"],
        ["Sprint 1", "1-2", "Yêu cầu và nền tảng", "Chốt vai trò, vòng đời ticket, hợp đồng API và mô hình dữ liệu; hoàn thiện proposal, bộ khung Laravel/React và migration PostgreSQL cốt lõi."],
        ["Sprint 2", "3-4", "Xác thực và dữ liệu nền", "Tạo Model/relationship/seeder; JWT login, refresh, logout, đổi mật khẩu; Policy/Gate; API người dùng, vai trò, phòng ban và danh mục."],
        ["Sprint 3", "5-6", "Ticket API cốt lõi", "Tạo mã ticket; API tạo, danh sách, chi tiết, tìm kiếm, lọc, sắp xếp và phân trang; giới hạn dữ liệu theo vai trò."],
        ["Sprint 4", "7-8", "Quy trình xử lý ticket", "Phân công/chuyển giao; ưu tiên, hạn xử lý, chuyển trạng thái; bình luận, ghi chú nội bộ và lịch sử thay đổi trong transaction."],
        ["Sprint 5", "9-10", "Frontend nền tảng và Auth", "Layout, router, auth state, Axios interceptor, refresh token, route guard; trang đăng nhập, hồ sơ và đổi mật khẩu."],
        ["Sprint 6", "11-12", "Frontend Ticket", "Danh sách, bộ lọc, tạo mới, chi tiết, bình luận và lịch sử; hàng đợi kỹ thuật viên, thao tác phân công và cập nhật trạng thái."],
        ["Sprint 7", "13-14", "Quản trị và Dashboard", "Giao diện quản lý danh mục, phòng ban, người dùng, vai trò và kết nối API; dashboard theo vai trò, thống kê và ticket quá hạn."],
        ["Sprint 8", "15-16", "Tích hợp và hoàn thiện", "Test API/UI/E2E, rà soát bảo mật và hiệu năng; hoàn thiện OpenAPI, Docker, CI/CD, dữ liệu demo, tài liệu chạy dự án và bản trình bày."],
    ],
]


def ensure_text_node(paragraph):
    texts = paragraph.xpath(".//w:t", namespaces=NS)
    if texts:
        return texts[0], texts[1:]
    runs = paragraph.xpath("./w:r", namespaces=NS)
    if runs:
        run = runs[0]
    else:
        run = etree.SubElement(paragraph, qn("r"))
    text = etree.SubElement(run, qn("t"))
    return text, []


def set_paragraph_text(paragraph, text):
    first, rest = ensure_text_node(paragraph)
    first.text = text
    if text.startswith(" ") or text.endswith(" "):
        first.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    else:
        first.attrib.pop("{http://www.w3.org/XML/1998/namespace}space", None)
    for node in rest:
        node.text = ""


def set_run_texts(paragraph, values):
    runs = paragraph.xpath("./w:r", namespaces=NS)
    while len(runs) < len(values):
        clone = deepcopy(runs[-1]) if runs else etree.Element(qn("r"))
        for t in clone.xpath(".//w:t", namespaces=NS):
            t.text = ""
        paragraph.append(clone)
        runs.append(clone)
    for idx, run in enumerate(runs):
        texts = run.xpath(".//w:t", namespaces=NS)
        if not texts:
            texts = [etree.SubElement(run, qn("t"))]
        value = values[idx] if idx < len(values) else ""
        texts[0].text = value
        if value.startswith(" ") or value.endswith(" "):
            texts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        else:
            texts[0].attrib.pop("{http://www.w3.org/XML/1998/namespace}space", None)
        for t in texts[1:]:
            t.text = ""


def set_black_runs(paragraph):
    for run in paragraph.xpath("./w:r", namespaces=NS):
        rpr = run.find(qn("rPr"))
        if rpr is None:
            rpr = etree.Element(qn("rPr"))
            run.insert(0, rpr)
        color = rpr.find(qn("color"))
        if color is None:
            color = etree.SubElement(rpr, qn("color"))
        color.set(qn("val"), "000000")


def set_title_style(paragraph):
    ppr = paragraph.find(qn("pPr"))
    if ppr is None:
        ppr = etree.Element(qn("pPr"))
        paragraph.insert(0, ppr)
    pstyle = ppr.find(qn("pStyle"))
    if pstyle is None:
        pstyle = etree.Element(qn("pStyle"))
        ppr.insert(0, pstyle)
    pstyle.set(qn("val"), "Title")


def collapse_blank_paragraph(paragraph):
    ppr = paragraph.find(qn("pPr"))
    if ppr is None:
        ppr = etree.Element(qn("pPr"))
        paragraph.insert(0, ppr)
    spacing = ppr.find(qn("spacing"))
    if spacing is None:
        spacing = etree.SubElement(ppr, qn("spacing"))
    spacing.set(qn("before"), "0")
    spacing.set(qn("after"), "0")
    spacing.set(qn("line"), "20")
    spacing.set(qn("lineRule"), "exact")
    runs = paragraph.xpath("./w:r", namespaces=NS)
    if not runs:
        runs = [etree.SubElement(paragraph, qn("r"))]
    for run in runs:
        rpr = run.find(qn("rPr"))
        if rpr is None:
            rpr = etree.Element(qn("rPr"))
            run.insert(0, rpr)
        for tag in ("sz", "szCs"):
            node = rpr.find(qn(tag))
            if node is None:
                node = etree.SubElement(rpr, qn(tag))
            node.set(qn("val"), "2")


OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with ZipFile(REFERENCE, "r") as zin:
    root = etree.fromstring(zin.read("word/document.xml"))
    body = root.find("w:body", NS)
    direct_paragraphs = body.findall("w:p", NS)
    if len(direct_paragraphs) != 85:
        raise RuntimeError(f"Expected 85 body paragraphs, got {len(direct_paragraphs)}")

    for index, text in paragraph_text.items():
        set_paragraph_text(direct_paragraphs[index], text)

    set_run_texts(direct_paragraphs[3], ["Tên đề tài: ", "Xây dựng Hệ thống Quản lý Yêu cầu Hỗ trợ Công nghệ Thông tin trong Doanh nghiệp"])
    set_run_texts(direct_paragraphs[8], ["Giảng viên hướng dẫn: ", "[Họ và tên giảng viên]"])
    set_title_style(direct_paragraphs[0])
    for index in (0, 2, 9, 17, 18, 25, 26, 35, 40, 47, 64, 65, 75, 77):
        set_black_runs(direct_paragraphs[index])
    for index in range(54, 64):
        collapse_blank_paragraph(direct_paragraphs[index])

    xml_tables = body.findall("w:tbl", NS)
    if len(xml_tables) != 3:
        raise RuntimeError(f"Expected 3 tables, got {len(xml_tables)}")
    for ti, data in enumerate(tables):
        rows = xml_tables[ti].findall("w:tr", NS)
        if len(rows) != len(data):
            raise RuntimeError(f"Table {ti} row count mismatch")
        for ri, values in enumerate(data):
            cells = rows[ri].findall("w:tc", NS)
            if len(cells) != len(values):
                raise RuntimeError(f"Table {ti} row {ri} cell count mismatch")
            for ci, value in enumerate(values):
                paragraphs = cells[ci].findall("w:p", NS)
                if not paragraphs:
                    paragraphs = [etree.SubElement(cells[ci], qn("p"))]
                set_paragraph_text(paragraphs[0], value)
                for extra in paragraphs[1:]:
                    set_paragraph_text(extra, "")

    # Match the reference composition: keep the Technology heading at the end
    # of page 2 and start its table cleanly at the top of page 3.
    page_break_paragraph = etree.Element(qn("p"))
    page_break_run = etree.SubElement(page_break_paragraph, qn("r"))
    page_break = etree.SubElement(page_break_run, qn("br"))
    page_break.set(qn("type"), "page")
    body.insert(body.index(xml_tables[1]), page_break_paragraph)

    document_xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone="yes")
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = document_xml if info.filename == "word/document.xml" else zin.read(info.filename)
            zout.writestr(info, data)

print(OUTPUT)
