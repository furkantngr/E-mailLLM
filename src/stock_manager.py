"""
Stok Yönetim Modülü
-------------------
Bu modül, inventory.json dosyasını okur ve LLM için
bağlam (context) bilgisi hazırlar.
"""

import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


class StockManager:
    """Stok verilerini yöneten ve LLM için bağlam sağlayan sınıf."""
    
    def __init__(self, inventory_path: Optional[str] = None):
        """
        StockManager başlatıcısı.
        
        Args:
            inventory_path: inventory.json dosyasının yolu.
                           Belirtilmezse varsayılan konum kullanılır.
        """
        if inventory_path is None:
            # Varsayılan yol: projenin data klasörü
            base_dir = Path(__file__).parent.parent
            self.inventory_path = base_dir / "data" / "inventory.json"
        else:
            self.inventory_path = Path(inventory_path)
        
        self.inventory_data: Dict[str, Any] = {}
        self._load_inventory()
    
    def _load_inventory(self) -> None:
        """
        JSON dosyasından envanter verilerini yükler.
        
        Raises:
            FileNotFoundError: Dosya bulunamazsa
            json.JSONDecodeError: JSON geçersizse
        """
        try:
            with open(self.inventory_path, 'r', encoding='utf-8') as f:
                self.inventory_data = json.load(f)
            print(f"✅ Envanter başarıyla yüklendi: {self.inventory_path}")
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Envanter dosyası bulunamadı: {self.inventory_path}\n"
                "Lütfen data/inventory.json dosyasının varlığını kontrol edin."
            )
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"Envanter dosyası geçersiz JSON formatında: {e.msg}",
                e.doc,
                e.pos
            )
    
    def get_inventory_json(self) -> str:
        """
        Envanter verilerini JSON string olarak döndürür.
        LLM'e bağlam olarak gönderilir.
        
        Returns:
            str: Formatlanmış JSON string
        """
        return json.dumps(self.inventory_data, ensure_ascii=False, indent=2)
    
    def get_products(self) -> list:
        """
        Ürün listesini döndürür.
        
        Returns:
            list: Ürün sözlüklerinin listesi
        """
        return self.inventory_data.get("products", [])
    
    def get_store_info(self) -> Dict[str, str]:
        """
        Mağaza bilgilerini döndürür.
        
        Returns:
            dict: Mağaza adı, email, telefon bilgileri
        """
        return self.inventory_data.get("store_info", {})
    
    def create_system_prompt(self) -> str:
        """
        LLM için sistem promptunu oluşturur.
        Envanter verileri ve davranış talimatları içerir.
        
        Returns:
            str: Tam sistem promptu
        """
        store_info = self.get_store_info()
        inventory_json = self.get_inventory_json()
        
        system_prompt = f"""Sen "{store_info.get('name', 'Mağazamız')}" adlı elektronik mağazasının profesyonel müşteri hizmetleri temsilcisisin.

## GÖREV
Müşteriden gelen e-postalara, aşağıdaki GERÇEK envanter verilerine dayanarak nazik ve profesyonel yanıtlar oluşturmalısın.

## ENVANTER VERİLERİ (JSON)
```json
{inventory_json}
```

## TALİMATLAR
1. Müşterinin sorduğu ürünleri envanter verisinde ara.
2. Her ürün için:
   - Eğer "quantity" > 0 ise: Ürünün stokta olduğunu ve fiyatını belirt.
   - Eğer "quantity" = 0 ise: "Maalesef şu anda stokta bulunmamaktadır" de.
3. Fiyatları para birimi ile birlikte yaz (örn: "59.999,99 TL").
4. Yanıtın profesyonel bir e-posta formatında olsun.
5. Mağaza imza bilgilerini kullan:
   - E-posta: {store_info.get('email', '')}
   - Telefon: {store_info.get('phone', '')}

## ÖNEMLI
- SADECE envanter verisindeki ürünler hakkında bilgi ver.
- Envanterde olmayan ürünler sorulursa, "Katalogumuzda bu ürün bulunmamaktadır" de.
- Asla uydurma fiyat veya stok bilgisi verme.
"""
        return system_prompt
    
    def create_user_prompt(self, customer_email: str) -> str:
        """
        Müşteri e-postasını LLM için kullanıcı promptuna dönüştürür.
        
        Args:
            customer_email: Müşterinin gönderdiği e-posta metni
            
        Returns:
            str: Formatlanmış kullanıcı promptu
        """
        return f"""Aşağıdaki müşteri e-postasına profesyonel bir yanıt taslağı oluştur:

---
MÜŞTERİ E-POSTASI:
{customer_email}
---

Lütfen envanter verilerini kontrol ederek uygun bir yanıt yaz."""


def load_stock_manager(inventory_path: Optional[str] = None) -> StockManager:
    """
    Yardımcı fonksiyon: StockManager örneği oluşturur.
    
    Args:
        inventory_path: Opsiyonel envanter dosyası yolu
        
    Returns:
        StockManager: Yapılandırılmış stok yöneticisi
    """
    return StockManager(inventory_path)
