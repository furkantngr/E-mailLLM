"""
Otomatik E-posta Cevaplama ve Stok Kontrol Sistemi
==================================================
Bu uygulama, müşteri e-postalarını analiz eder ve yerel LLM (Ollama)
kullanarak stok durumuna dayalı profesyonel yanıtlar üretir.

Kullanım:
    python main.py

Gereksinimler:
    - Ollama kurulu ve çalışır durumda olmalı
    - llama3 veya mistral modeli indirilmiş olmalı
"""

from src.llm_client import OllamaClient, create_client
from src.stock_manager import StockManager, load_stock_manager


def print_banner():
    """Uygulama başlık banner'ını yazdırır."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║     📧 Otomatik E-posta Cevaplama ve Stok Kontrol Sistemi    ║
║                    Powered by Ollama LLM                     ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_section(title: str, content: str):
    """Formatlı bir bölüm yazdırır."""
    print(f"\n{'='*60}")
    print(f"📌 {title}")
    print('='*60)
    print(content)


def process_customer_email(
    customer_email: str,
    llm_client: OllamaClient,
    stock_manager: StockManager
) -> str:
    """
    Müşteri e-postasını işler ve yanıt üretir.
    
    Args:
        customer_email: Müşterinin gönderdiği e-posta metni
        llm_client: Ollama client örneği
        stock_manager: Stok yöneticisi örneği
        
    Returns:
        str: LLM tarafından üretilen e-posta yanıtı
    """
    # Sistem ve kullanıcı promptlarını hazırla
    system_prompt = stock_manager.create_system_prompt()
    user_prompt = stock_manager.create_user_prompt(customer_email)
    
    # LLM'den yanıt al
    print("\n⏳ LLM yanıt üretiyor, lütfen bekleyin...")
    response = llm_client.generate_response(
        prompt=user_prompt,
        system_prompt=system_prompt
    )
    
    return response


def run_demo():
    """Demo senaryolarını çalıştırır."""
    
    # Örnek müşteri e-postaları
    demo_emails = [
        {
            "title": "Stokta Olan Ürün Sorgusu",
            "content": """Merhaba,

Elinizde iPhone 15 Pro ve MacBook Air var mı? 
Fiyatları nedir? Acil ihtiyacım var.

Teşekkürler,
Ahmet Yılmaz"""
        },
        {
            "title": "Stokta Olmayan Ürün Sorgusu", 
            "content": """İyi günler,

MacBook Pro 14 inç ve iPhone 15 Pro Max almak istiyorum.
Stokta var mı, fiyatları ne kadar?

Saygılarımla,
Zeynep Kaya"""
        },
        {
            "title": "Katalogda Olmayan Ürün",
            "content": """Merhaba,

Sony PlayStation 5 satıyor musunuz? Varsa fiyatı nedir?

İyi çalışmalar."""
        }
    ]
    
    print_banner()
    
    try:
        # Bileşenleri başlat
        print("🔧 Sistem başlatılıyor...")
        stock_manager = load_stock_manager()
        llm_client = create_client(model="gpt-oss:120b-cloud")  # veya "mistral"
        
        # Bağlantı kontrolü
        print("🔌 Ollama bağlantısı kontrol ediliyor...")
        if not llm_client.check_connection():
            print("\n❌ HATA: Ollama sunucusuna bağlanılamadı!")
            print("📋 Çözüm önerileri:")
            print("   1. Ollama'nın kurulu olduğundan emin olun")
            print("   2. Terminal'de 'ollama serve' komutunu çalıştırın")
            print("   3. 'ollama pull llama3' ile modeli indirin")
            return
        
        print("✅ Ollama bağlantısı başarılı!")
        
        # Mevcut stok durumunu göster
        print_section("📦 MEVCUT ENVANTER", stock_manager.get_inventory_json())
        
        # Demo e-postalarını işle
        # NOT: Tüm e-postaları işlemek zaman alabilir, 
        # sadece ilkini işleyelim
        demo = demo_emails[0]
        print_section(f"📨 MÜŞTERİ E-POSTASI: {demo['title']}", demo['content'])
        
        # E-postayı işle
        response = process_customer_email(
            customer_email=demo['content'],
            llm_client=llm_client,
            stock_manager=stock_manager
        )
        
        print_section("📤 ÜRETİLEN YANIT", response)
        
        # Kullanıcıya diğer demoları çalıştırma seçeneği sun
        print("\n" + "="*60)
        print("✨ Demo tamamlandı!")
        print("="*60)
        print("\n💡 Diğer örnek e-postaları da test edebilirsiniz:")
        for i, email in enumerate(demo_emails[1:], 2):
            print(f"   {i}. {email['title']}")
        
    except ConnectionError as e:
        print(f"\n❌ BAĞLANTI HATASI:\n{e}")
    except FileNotFoundError as e:
        print(f"\n❌ DOSYA HATASI:\n{e}")
    except RuntimeError as e:
        print(f"\n❌ ÇALIŞMA ZAMANI HATASI:\n{e}")
    except Exception as e:
        print(f"\n❌ BEKLENMEDİK HATA:\n{type(e).__name__}: {e}")


def interactive_mode():
    """
    Etkileşimli mod: Kullanıcı kendi e-postalarını girebilir.
    """
    print_banner()
    
    try:
        stock_manager = load_stock_manager()
        llm_client = create_client(model="llama3")
        
        if not llm_client.check_connection():
            print("❌ Ollama bağlantısı kurulamadı!")
            return
        
        print("✅ Sistem hazır!")
        print("\n📦 Mevcut ürünler:")
        for product in stock_manager.get_products():
            status = "✅ Stokta" if product['quantity'] > 0 else "❌ Tükendi"
            print(f"   - {product['name']}: {status}")
        
        print("\n" + "-"*60)
        print("Müşteri e-postasını girin (bitirmek için boş satır + Enter):")
        print("-"*60)
        
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        
        if lines:
            customer_email = "\n".join(lines)
            response = process_customer_email(customer_email, llm_client, stock_manager)
            print_section("📤 ÜRETİLEN YANIT", response)
        else:
            print("⚠️ E-posta metni girilmedi.")
            
    except KeyboardInterrupt:
        print("\n\n👋 Çıkış yapılıyor...")
    except Exception as e:
        print(f"\n❌ HATA: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        # Etkileşimli mod
        interactive_mode()
    else:
        # Demo modu
        run_demo()
