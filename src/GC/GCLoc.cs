using System;
using KSP.Localization;

namespace GroundConstruction
{
    /// <summary>
    /// GroundConstruction 汉化 · 本地化辅助。
    ///
    /// 设计要点（对齐 MKS 系列汉化的经验）：
    ///  1. 所有界面文本走 #LOC_GC_* 键，DLL 内不含中文。
    ///  2. 词典缺失时回退到键名本身，便于发现漏译（而不是显示空白）。
    ///  3. 不在词典里使用 {0} 占位符 —— KSP 的 Localizer.Format 对占位符
    ///     处理有版本差异，本项目统一用字符串拼接。
    ///     因此 Loc(string) 只做纯文本查表，带参数的文本在调用处拼接。
    /// </summary>
    public static class GCLoc
    {
        /// <summary>查表：键 -> 本地化文本。键不存在时返回键名本身。</summary>
        public static string Loc(string key)
        {
            if (string.IsNullOrEmpty(key)) return string.Empty;
            if (key[0] != '#') return key;          // 已经是普通文本
            var s = Localizer.Format(key);
            return string.IsNullOrEmpty(s) ? key : s;
        }

        /// <summary>
        /// 拼接：把 #LOC 键与运行时值组合。
        /// 例：Cat("#LOC_GC_X_Need", resourceName) => "需要 金属"
        /// </summary>
        public static string Cat(params string[] parts)
        {
            if (parts == null || parts.Length == 0) return string.Empty;
            var sb = new System.Text.StringBuilder();
            foreach (var p in parts)
            {
                if (string.IsNullOrEmpty(p)) continue;
                sb.Append(Loc(p));
            }
            return sb.ToString();
        }
    }
}
