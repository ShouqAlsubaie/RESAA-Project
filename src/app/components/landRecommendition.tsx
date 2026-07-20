import React, { useState, useEffect, useCallback } from "react";
import {
  Loader2, AlertTriangle, TrendingUp,
} from "lucide-react";
import { PriceService, RecommendResult } from "../services/PriceService";

type Props = {
  area_sqm:       number;
  neighborhood:   string;
  classification: string;
  property_type:  string;
  plan_no:        string;
  parcel_no:      string;
  current_price:  number;
};

// ── Helpers ────────────────────────────────────────────────────────────────────

function typeAction(type: string): string {
  if (type.includes("شقة"))          return "تطوير وحدات سكنية للبيع أو الإيجار";
  if (type.includes("فيلا"))         return "بناء فيلا سكنية وبيعها";
  if (type.includes("وحدة تجارية")) return "تطوير وحدات تجارية للبيع أو الإيجار";
  if (type.includes("محل"))          return "تطوير محلات تجارية";
  if (type.includes("مكتب"))         return "تطوير مكاتب إدارية";
  if (type.includes("مبنى"))         return "بناء مبنى سكني متعدد الطوابق";
  return                                     "بيع الأرض مباشرة دون تطوير";
}


// ── Component ──────────────────────────────────────────────────────────────────

export default function LandRecommendation({
  area_sqm, neighborhood, classification, property_type,
  plan_no, parcel_no, current_price,
}: Props) {
  const [result,  setResult]  = useState<RecommendResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error,   setError]   = useState<string | null>(null);

  const fetchRecommendations = useCallback(() => {
    setLoading(true);
    setError(null);
    PriceService.recommend({
      area_sqm, neighborhood, classification, property_type,
      plan_no, parcel_no,
      land_price:         current_price,
      development_budget: 0,
    })
      .then(setResult)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [area_sqm, neighborhood, classification, property_type, plan_no, parcel_no, current_price]);

  useEffect(() => {
    fetchRecommendations();
  }, [fetchRecommendations]);



  return (
    <div className="mt-4 bg-white border border-emerald-100 rounded-xl p-6 shadow-sm space-y-6">

      {/* Loading */}
      {loading && (
        <div className="flex flex-col items-center justify-center py-8 gap-3 text-slate-500">
          <Loader2 className="w-6 h-6 animate-spin text-emerald-500" />
          <span className="text-sm">جارٍ تحليل الخيارات الاستثمارية...</span>
        </div>
      )}

      {/* Error */}
      {error && !loading && (
        <div className="flex items-center gap-2 text-red-500 text-sm bg-red-50 p-3 rounded-lg">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Results */}
      {result && !loading && (
        <div className="space-y-4">

          {/* ── Best use ── */}
          <div className="grid grid-cols-2 gap-6">
            <div className="p-4 bg-slate-50 rounded-lg border border-slate-100 text-center">
              <div className="text-xs text-slate-500 font-bold mb-2">الاستخدام الأمثل</div>
              <div className="text-2xl font-black text-[#30364F]">{result.best_use}</div>
              <div className="text-[14px] text-slate-400 mt-1">{typeAction(result.best_use)}</div>
            </div>

            <div className="p-4 bg-slate-50 rounded-lg border border-slate-100 text-center">
              <div className="text-xs text-slate-500 font-bold mb-2">مضاعف القيمة</div>
              <div className="text-2xl font-black text-[#30364F]">
                {result.best_multiplier}x
              </div>
              <div className="text-[12px] text-emerald-600 mt-1 flex items-center justify-center gap-1">
                <TrendingUp className="w-3 h-3" /> مقارنةً بالأرض الخام
              </div>
            </div>
          </div>


          {/* Footer */}
          <p className="text-[12px] text-slate-400 text-center border-t border-slate-100 pt-3">
            التوصيات مبنية على {result.recommendations.reduce((a, b) => a + b.tx_count, 0)} صفقة عقارية فعلية في حي {neighborhood}
          </p>
        </div>
      )}
    </div>
  );
}