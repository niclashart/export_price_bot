const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Product {
  sku: string;
  name: string;
  length_cm: number;
  width_cm: number;
  height_cm: number;
  weight_kg: number;
  packed_length_cm: number | null;
  packed_width_cm: number | null;
  packed_height_cm: number | null;
  packed_weight_kg: number | null;
  stock_quantity: number;
}

export interface PackagingResult {
  pallets: number;
  pallet_type: string;
  cartons: number;
  items_per_pallet: number;
  items_per_carton: number;
  total_weight_kg: number;
  total_volume_m3: number;
}

export interface ShippingOption {
  carrier: string;
  price: number;
  currency: string;
  transit_days: number | null;
}

export interface CalculateResponse {
  product: Product;
  packaging: PackagingResult;
  shipping_options: ShippingOption[];
}

export interface CalculationHistory {
  id: number;
  product_sku: string;
  quantity: number;
  destination_country: string;
  total_pallets: number;
  total_weight_kg: number;
  best_carrier: string | null;
  best_price: number | null;
  created_at: string;
}

export interface ImportResult {
  rows_imported: number;
  carrier_name: string;
  errors: string[];
}

export interface Carrier {
  id: number;
  name: string;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `API Error: ${res.status}`);
  }
  return res.json();
}

export const api = {
  getProducts: () => request<Product[]>("/api/products"),
  getProduct: (sku: string) => request<Product>(`/api/products/${sku}`),
  calculate: (data: {
    product_id: string;
    quantity: number;
    destination_country: string;
    packaging_preference?: string;
  }) =>
    request<CalculateResponse>("/api/calculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    }),
  importPrices: (file: File, carrierName?: string) => {
    const formData = new FormData();
    formData.append("file", file);
    if (carrierName) {
      return request<ImportResult>(
        `/api/import/prices?carrier_name=${encodeURIComponent(carrierName)}`,
        { method: "POST", body: formData },
      );
    }
    return request<ImportResult>("/api/import/prices", {
      method: "POST",
      body: formData,
    });
  },
  getCarriers: () => request<Carrier[]>("/api/shipping/carriers"),
  getHistory: () => request<CalculationHistory[]>("/api/shipping/calculations"),
};
