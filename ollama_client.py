import requests
import json
import logging
from typing import Optional, List, Dict, Any
from config import config

class OllamaClient:
    """Client for interacting with Ollama AI models."""
    
    def __init__(self, logger=None):
        self.base_url = config.OLLAMA_URL
        self.model = config.OLLAMA_MODEL
        self.logger = logger or logging.getLogger(__name__)
    
    def generate_search_strategy(self, user_query: str) -> Optional[str]:
        """Generate a comprehensive search strategy for the query."""
        try:
            self.logger.info(f"Generating search strategy for: {user_query}")
            
            prompt = f"""Du är en expert på informationssökning och strategisk planering.

Användaren vill veta: "{user_query}"

Din uppgift är att skapa en detaljerad sökstrategi som beskriver hur vi ska utforska detta ämne systematiskt.

Strategin ska innehålla:
1. **Huvudkategorier** att utforska (t.ex. företagsinfo, produkter, nyheter, teknik)
2. **Söksekvens** - i vilken ordning vi ska söka
3. **Djup vs bredd** - var vi ska fokusera
4. **Kritiska aspekter** som inte får missas
5. **Röda flaggor** - vad som kan vara felaktigt eller irrelevant

Skriv en kort men detaljerad strategi (max 200 ord):"""

            response = self._call_ollama(prompt)
            if response:
                strategy = response.strip()
                self.logger.info(f"Generated search strategy: {strategy[:100]}...")
                return strategy
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error generating search strategy: {e}")
            return None
    
    def generate_search_term(self, user_query: str) -> Optional[str]:
        """Generate an optimized search term from user query."""
        try:
            self.logger.info(f"Generating search term from: {user_query}")
            
            prompt = f"""Du är en expert på att optimera söktermer för webb-sökning. 
Användaren har skrivit: "{user_query}"

Din uppgift är att skapa en kort, precis sökterm som ger bästa möjliga resultat i en sökmotor.
Söktermen ska vara:
- Kort och koncis (max 5-7 ord)
- Innehålla viktiga nyckelord
- Vara lämplig för webb-sökning
- Inte innehålla onödiga ord som "hitta", "information om", etc.

VIKTIGT för namn: Om söktermen innehåller ett namn, inkludera HELA namnet (förnamn + efternamn) för att få korrekta resultat.

Exempel:
Input: "Hitta relevant information om Bowter"
Output: "Bowter företag"

Input: "Vad kan du berätta om machine learning tekniker"
Output: "machine learning tekniker"

Input: "Kan du hitta all information om Jonas Uveseth"
Output: "Jonas Uveseth"

Input: "Undersök Tesla företag och deras produkter"
Output: "Tesla företag produkter"

VIKTIGT: För personnamn, använd ALLTID hela namnet (förnamn + efternamn) för att undvika felaktiga resultat.

Skriv bara söktermen, inget annat:"""

            response = self._call_ollama(prompt)
            if response:
                search_term = response.strip()
                self.logger.info(f"Generated search term: {search_term}")
                return search_term
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error generating search term: {e}")
            return None
    
    def assess_confidence_and_generate_next_search(self, 
                                                 collected_content: List[Dict[str, Any]], 
                                                 original_query: str,
                                                 current_iteration: int,
                                                 search_strategy: str = None) -> tuple[Optional[str], bool]:
        """Assess confidence in current information and generate next search term if needed."""
        try:
            self.logger.info(f"Assessing confidence and generating next search (iteration {current_iteration})")
            
            # Summarize collected content
            content_summary = self._summarize_content(collected_content)
            
            strategy_context = ""
            if search_strategy:
                strategy_context = f"\nSökstrategi: {search_strategy}"
            
            prompt = f"""Du är en AI-assistent som bedömer tillförlitligheten av samlad information och bestämmer om mer sökning behövs.

Originalfråga: "{original_query}"
Nuvarande iteration: {current_iteration}{strategy_context}

Samlad information hittills:
{content_summary}

Din uppgift är att:
1. **Bedöma tillförlitlighet**: Kan vi ge ett definitivt svar på originalfrågan?
2. **Identifiera luckor**: Vad saknas för en komplett förståelse?
3. **Generera nästa sökterm**: Om vi behöver mer info, vad ska vi söka efter?

VIKTIGT: Om du är OSÄKER eller informationen är MOTSTRIDIG, fortsätt söka.

Bedömning:
- **DEFINITIVT**: Vi har tillräckligt med information för ett säkert svar
- **OSÄKER**: Vi behöver mer information för att vara säkra
- **MOTSTRIDIG**: Information är motsägelsefull, behöver klargöring

För konkurs-frågor, tänk på:
- Har vi officiella källor (Kronofogden, domstolar)?
- Har vi senaste datum (2025)?
- Är informationen konsekvent?
- Behöver vi mer detaljer om processen?

Generera svaret i följande format:
TILLFÖRLITLIGHET: [DEFINITIVT/OSÄKER/MOTSTRIDIG]
ANLEDNING: [Kort förklaring]
NÄSTA_SÖKTERM: [Sökterm eller "STOPPA"]

Exempel:
TILLFÖRLITLIGHET: DEFINITIVT
ANLEDNING: Vi har officiella källor som bekräftar konkursen
NÄSTA_SÖKTERM: STOPPA

TILLFÖRLITLIGHET: OSÄKER
ANLEDNING: Vi har bara gamla nyheter, behöver senaste status
NÄSTA_SÖKTERM: Northvolt konkurs 2025 senaste status

VIKTIGT för namn: Om originalfrågan innehåller ett namn, inkludera HELA namnet (förnamn + efternamn) i nya söktermer för att undvika felaktiga resultat.

För personnamn, kontrollera:
- Är informationen om rätt person?
- Är namnet komplett (förnamn + efternamn)?
- Är informationen aktuell och relevant?"""

            response = self._call_ollama(prompt)
            if not response:
                return None, False
            
            # Parse response
            lines = response.strip().split('\n')
            confidence = "OSÄKER"  # Default
            reason = ""
            next_search = None
            
            for line in lines:
                if line.startswith("TILLFÖRLITLIGHET:"):
                    confidence = line.split(":", 1)[1].strip()
                elif line.startswith("ANLEDNING:"):
                    reason = line.split(":", 1)[1].strip()
                elif line.startswith("NÄSTA_SÖKTERM:"):
                    search_term = line.split(":", 1)[1].strip()
                    if search_term != "STOPPA":
                        next_search = search_term
            
            self.logger.info(f"Confidence assessment: {confidence} - {reason}")
            self.logger.info(f"Next search term: {next_search}")
            
            # Determine whether to continue based on confidence
            should_continue = confidence in ["OSÄKER", "MOTSTRIDIG"]
            self.logger.info(f"Should continue: {should_continue}")
            
            return next_search, should_continue
            
        except Exception as e:
            self.logger.error(f"Error in confidence assessment: {e}")
            return None, True  # Continue searching on error
    
    def generate_final_summary(self, collected_content: List[Dict[str, Any]], original_query: str) -> Optional[str]:
        """Generate a comprehensive summary of all collected information."""
        try:
            self.logger.info(f"Generating final summary for: {original_query}")
            
            # Summarize collected content
            content_summary = self._summarize_content(collected_content)
            
            prompt = f"""Du är en expert på att sammanfatta information och ge svar på användarens frågor.

Originalfråga: "{original_query}"

Samlad information:
{content_summary}

Din uppgift är att:
1. **Analysera all samlad information**
2. **Svara direkt på användarens fråga**
3. **Ge en sammanfattning av viktiga fakta**
4. **Identifiera eventuella luckor eller osäkerheter**

Skriv ett svar som:
- Svarar direkt på användarens fråga
- Innehåller viktiga fakta från samlad information
- Är tydligt och lättförståeligt
- Nämner källor när det är relevant
- Erkänner om information saknas

Format:
- **Svar på frågan**: [Direkt svar]
- **Viktiga fakta**: [Lista viktiga punkter]
- **Källor**: [Relevanta källor]
- **Osäkerheter**: [Om något är oklart]

Skriv en sammanfattning på svenska:"""

            response = self._call_ollama(prompt)
            if response:
                summary = response.strip()
                self.logger.info(f"Generated final summary: {summary[:100]}...")
                return summary
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error generating final summary: {e}")
            return None
    
    def analyze_content_and_generate_next_search(self, 
                                               collected_content: List[Dict[str, Any]], 
                                               original_query: str,
                                               current_iteration: int,
                                               search_strategy: str = None) -> Optional[str]:
        """Legacy method for backward compatibility."""
        next_search, _ = self.assess_confidence_and_generate_next_search(
            collected_content, original_query, current_iteration, search_strategy
        )
        return next_search
    
    def _summarize_content(self, content_list: List[Dict[str, Any]]) -> str:
        """Create a summary of collected content."""
        if not content_list:
            return "Ingen information samlad än."
        
        summary_parts = []
        total_content = len(content_list)
        
        # Group content by domain to understand coverage
        domains = {}
        for content in content_list:
            url = content.get('url', '')
            domain = url.split('/')[2] if len(url.split('/')) > 2 else 'unknown'
            if domain not in domains:
                domains[domain] = []
            domains[domain].append(content)
        
        summary_parts.append(f"Samlad information: {total_content} sidor från {len(domains)} olika källor")
        
        # Show domain coverage
        domain_summary = []
        for domain, contents in list(domains.items())[:5]:  # Top 5 domains
            domain_summary.append(f"  - {domain}: {len(contents)} sidor")
        if domain_summary:
            summary_parts.append("Källor:\n" + "\n".join(domain_summary))
        
        # Show content previews with key information
        summary_parts.append("Innehållsöversikt:")
        for i, content in enumerate(content_list[:5], 1):  # Show more items
            title = content.get('title', 'No title')
            url = content.get('url', 'No URL')
            content_text = content.get('content', '')
            
            # Extract key information (dates, numbers, names)
            key_info = []
            if '2025' in content_text or '2024' in content_text:
                key_info.append("Innehåller datum")
            if any(word in content_text.lower() for word in ['konkurs', 'bankrupt', 'miljard', 'miljon']):
                key_info.append("Innehåller finansiell info")
            if any(word in content_text.lower() for word in ['officiell', 'kronofogden', 'domstol']):
                key_info.append("Innehåller officiella källor")
            
            content_preview = content_text[:400] + "..." if len(content_text) > 400 else content_text
            
            summary_parts.append(f"{i}. {title}\n   URL: {url}\n   {' | '.join(key_info) if key_info else 'Ingen nyckelinfo'}\n   Innehåll: {content_preview}")
        
        return "\n\n".join(summary_parts)
    
    def _call_ollama(self, prompt: str) -> Optional[str]:
        """Make a call to Ollama API."""
        try:
            url = f"{self.base_url}/api/generate"
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }
            
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', '').strip()
            else:
                self.logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error calling Ollama: {e}")
            return None
    
    def health_check(self) -> bool:
        """Check if Ollama is available."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception:
            return False

# Global Ollama client instance
ollama_client = OllamaClient() 