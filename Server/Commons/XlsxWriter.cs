using System.IO.Compression;
using System.Security;
using System.Text;

namespace Server.Commons;

// Sinh tệp Excel (.xlsx, OpenXML SpreadsheetML) một trang tính, ô dạng chuỗi nội tuyến, dòng tiêu đề in đậm.
public static class XlsxWriter
{
    public const string ContentType = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

    // T16.13 [Service] Tạo file .xlsx
    public static byte[] Tao(string tenTrang, IReadOnlyList<string> tieuDe, IEnumerable<IEnumerable<string?>> dong)
    {
        using var ms = new MemoryStream();
        using (var zip = new ZipArchive(ms, ZipArchiveMode.Create, leaveOpen: true))
        {
            Ghi(zip, "[Content_Types].xml",
                "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>" +
                "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\">" +
                "<Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/>" +
                "<Default Extension=\"xml\" ContentType=\"application/xml\"/>" +
                "<Override PartName=\"/xl/workbook.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml\"/>" +
                "<Override PartName=\"/xl/worksheets/sheet1.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/>" +
                "<Override PartName=\"/xl/styles.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml\"/>" +
                "</Types>");
            Ghi(zip, "_rels/.rels",
                "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>" +
                "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">" +
                "<Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"xl/workbook.xml\"/>" +
                "</Relationships>");
            Ghi(zip, "xl/workbook.xml",
                "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>" +
                "<workbook xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\" xmlns:r=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships\">" +
                $"<sheets><sheet name=\"{XmlText(tenTrang)}\" sheetId=\"1\" r:id=\"rId1\"/></sheets></workbook>");
            Ghi(zip, "xl/_rels/workbook.xml.rels",
                "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>" +
                "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">" +
                "<Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet\" Target=\"worksheets/sheet1.xml\"/>" +
                "<Relationship Id=\"rId2\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles\" Target=\"styles.xml\"/>" +
                "</Relationships>");
            Ghi(zip, "xl/styles.xml",
                "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>" +
                "<styleSheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\">" +
                "<fonts count=\"2\"><font><sz val=\"11\"/><name val=\"Times New Roman\"/></font><font><b/><sz val=\"11\"/><name val=\"Times New Roman\"/></font></fonts>" +
                "<fills count=\"2\"><fill><patternFill patternType=\"none\"/></fill><fill><patternFill patternType=\"gray125\"/></fill></fills>" +
                "<borders count=\"1\"><border><left/><right/><top/><bottom/><diagonal/></border></borders>" +
                "<cellStyleXfs count=\"1\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\"/></cellStyleXfs>" +
                "<cellXfs count=\"2\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\" xfId=\"0\"/><xf numFmtId=\"0\" fontId=\"1\" fillId=\"0\" borderId=\"0\" xfId=\"0\" applyFont=\"1\"/></cellXfs>" +
                "</styleSheet>");

            var sheet = new StringBuilder();
            sheet.Append("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>")
                .Append("<worksheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\">")
                .Append("<sheetViews><sheetView workbookViewId=\"0\"><pane ySplit=\"1\" topLeftCell=\"A2\" activePane=\"bottomLeft\" state=\"frozen\"/></sheetView></sheetViews>")
                .Append($"<cols><col min=\"1\" max=\"{tieuDe.Count}\" width=\"24\" customWidth=\"1\"/></cols><sheetData>");
            GhiDong(sheet, 1, tieuDe, kieu: 1);
            var soDong = 1;
            foreach (var d in dong) GhiDong(sheet, ++soDong, d, kieu: 0);
            sheet.Append("</sheetData></worksheet>");
            Ghi(zip, "xl/worksheets/sheet1.xml", sheet.ToString());
        }
        return ms.ToArray();
    }

    private static void GhiDong(StringBuilder sb, int soDong, IEnumerable<string?> o, int kieu)
    {
        sb.Append($"<row r=\"{soDong}\">");
        var cot = 0;
        foreach (var giaTri in o)
        {
            sb.Append($"<c r=\"{TenCot(cot++)}{soDong}\" t=\"inlineStr\"{(kieu > 0 ? $" s=\"{kieu}\"" : "")}><is><t xml:space=\"preserve\">")
                .Append(XmlText(giaTri))
                .Append("</t></is></c>");
        }
        sb.Append("</row>");
    }

    private static string TenCot(int chiSo)
    {
        var ten = "";
        for (chiSo++; chiSo > 0; chiSo = (chiSo - 1) / 26) ten = (char)('A' + (chiSo - 1) % 26) + ten;
        return ten;
    }

    private static string XmlText(string? giaTri) =>
        SecurityElement.Escape(new string((giaTri ?? "").Where(ch => ch is '\t' or '\n' or '\r' || ch >= ' ').ToArray()));

    private static void Ghi(ZipArchive zip, string ten, string noiDung)
    {
        using var w = new StreamWriter(zip.CreateEntry(ten, CompressionLevel.Optimal).Open(), new UTF8Encoding(false));
        w.Write(noiDung);
    }
}
