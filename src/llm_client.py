"""
LLM Client Modülü
-----------------
Bu modül, yerel Ollama sunucusu ile iletişim kurar.
Varsayılan model olarak 'llama3' kullanılır, ancak 'mistral' de desteklenir.
"""

import requests
import json
from typing import Optional


class OllamaClient:
    """Ollama API ile iletişim kuran client sınıfı."""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3"):
        """
        OllamaClient başlatıcısı.
        
        Args:
            base_url: Ollama sunucusunun adresi (varsayılan: localhost:11434)
            model: Kullanılacak LLM modeli (varsayılan: llama3)
        """
        self.base_url = base_url
        self.model = model
        self.generate_endpoint = f"{base_url}/api/generate"
    
    def check_connection(self) -> bool:
        """
        Ollama sunucusunun çalışıp çalışmadığını kontrol eder.
        
        Returns:
            bool: Sunucu erişilebilir ise True, değilse False
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def generate_response(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        LLM'den yanıt üretir.
        
        Args:
            prompt: Kullanıcı promptu (müşteri e-postası)
            system_prompt: Sistem promptu (bağlam ve talimatlar)
            
        Returns:
            str: LLM'in ürettiği yanıt
            
        Raises:
            ConnectionError: Ollama sunucusuna bağlanılamazsa
            RuntimeError: API isteği başarısız olursa
        """
        # Önce bağlantıyı kontrol et
        if not self.check_connection():
            raise ConnectionError(
                "Ollama sunucusuna bağlanılamadı! "
                "Lütfen Ollama'nın çalıştığından emin olun.\n"
                "Ollama'yı başlatmak için terminalde 'ollama serve' komutunu çalıştırın."
            )
        
        # İstek payload'ını hazırla
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False  # Tek seferde tam yanıt al
        }
        
        # Sistem promptu varsa ekle
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            # API isteğini gönder
            response = requests.post(
                self.generate_endpoint,
                json=payload,
                timeout=120  # LLM yanıtı zaman alabilir
            )
            response.raise_for_status()
            
            # Yanıtı parse et
            result = response.json()
            return result.get("response", "")
            
        except requests.exceptions.Timeout:
            raise RuntimeError("Ollama yanıt süresi aşıldı. Model çok büyük olabilir.")
        except requests.exceptions.HTTPError as e:
            raise RuntimeError(f"Ollama API hatası: {e}")
        except json.JSONDecodeError:
            raise RuntimeError("Ollama'dan geçersiz yanıt alındı.")


def create_client(model: str = "llama3") -> OllamaClient:
    """
    Yardımcı fonksiyon: OllamaClient örneği oluşturur.
    
    Args:
        model: Kullanılacak model (varsayılan: llama3)
        
    Returns:
        OllamaClient: Yapılandırılmış client
    """
    return OllamaClient(model=model)
