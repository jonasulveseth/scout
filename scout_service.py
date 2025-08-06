import asyncio
import time
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from models import ScoutSession, ScoutStatus, ScoutRequest
from database import db
from brain_client import brain_client
from simple_scraper import simple_scraper
from config import config

class ScoutService:
    """Main service for ScoutAI functionality."""
    
    def __init__(self):
        self.active_sessions: Dict[str, asyncio.Task] = {}
    
    def create_session(self, request: ScoutRequest) -> ScoutSession:
        """Create a new scout session."""
        scout_id = f"scout-{uuid.uuid4().hex[:8]}"
        
        session = ScoutSession(
            scout_id=scout_id,
            search_term=request.search_term,
            status=ScoutStatus.PENDING,
            created_at=datetime.now(),
            max_urls=request.max_urls or config.MAX_URLS,
            time_limit_seconds=request.time_limit_seconds or config.TIME_LIMIT_SECONDS,
            visited_urls=[],
            error_message=None
        )
        
        # Save to database
        if db.create_session(session):
            return session
        else:
            raise Exception("Failed to create session in database")
    
    async def start_scouting(self, scout_id: str, web_session_id: str = None) -> bool:
        """Start the scouting process for a session."""
        session = db.get_session(scout_id)
        if not session:
            return False
        
        # Update status to running
        session.status = ScoutStatus.RUNNING
        session.started_at = datetime.now()
        db.update_session(session)
        
        try:
            # Start async scouting task
            task = asyncio.create_task(self._scout_process(session, web_session_id))
            self.active_sessions[scout_id] = task
            
            # Wait for completion or timeout
            await asyncio.wait_for(task, timeout=session.time_limit_seconds)
            
            return True
            
        except asyncio.TimeoutError:
            # Timeout reached
            session.status = ScoutStatus.STOPPED
            session.error_message = "Scouting session timed out"
            db.update_session(session)
            return False
            
        except Exception as e:
            # Error occurred
            session.status = ScoutStatus.FAILED
            session.error_message = str(e)
            db.update_session(session)
            return False
        
        finally:
            # Clean up task
            if scout_id in self.active_sessions:
                del self.active_sessions[scout_id]
    
    async def _scout_process(self, session: ScoutSession, web_session_id: str = None):
        """Main scouting process with iterative AI-driven search."""
        try:
            # Create a logger for this session
            import logging
            # Use web_session_id for logging if provided, otherwise use scout_id
            logger_name = f"scout_{web_session_id}" if web_session_id else f"scout_{session.scout_id}"
            logger = logging.getLogger(logger_name)
            
            # Create instances
            from simple_scraper import SimpleWebScraper
            from ollama_client import OllamaClient
            scraper = SimpleWebScraper(logger=logger)
            ollama = OllamaClient(logger=logger)
            
            # Check if Ollama is available
            if not ollama.health_check():
                logger.warning("Ollama not available, falling back to direct search")
                await self._fallback_scout_process(session, web_session_id)
                return
            
            # Step 1: Generate search strategy and optimized search term
            original_query = session.search_term
            logger.info(f"Original query: {original_query}")
            
            # Generate search strategy first
            logger.info("🤖 AI: Generating search strategy...")
            search_strategy = ollama.generate_search_strategy(original_query)
            if search_strategy:
                logger.info(f"📋 AI: Search strategy: {search_strategy[:100]}...")
                session.search_strategy = search_strategy
                db.update_session(session)
            else:
                logger.warning("Failed to generate search strategy")
                search_strategy = None
            
            # Generate optimized search term
            logger.info("🤖 AI: Generating optimized search term...")
            optimized_search_term = ollama.generate_search_term(original_query)
            if not optimized_search_term:
                logger.warning("Failed to generate optimized search term, using original")
                optimized_search_term = original_query
            
            logger.info(f"✅ AI: Optimized search term: '{optimized_search_term}'")
            
            # Save optimized search term to session
            session.optimized_search_term = optimized_search_term
            db.update_session(session)
            
            # Step 2: Iterative search loop
            all_scraped_data = []
            current_iteration = 1
            max_iterations = 5  # Prevent infinite loops
            
            while (len(session.visited_urls) < session.max_urls and 
                   current_iteration <= max_iterations):
                
                logger.info(f"🔄 === Starting iteration {current_iteration} ===")
                
                # Search with current term
                if current_iteration == 1:
                    search_term = optimized_search_term
                else:
                    # Assess confidence and generate next search term if needed
                    logger.info("🤖 AI: Assessing confidence and generating next search term...")
                    next_search, should_continue = ollama.assess_confidence_and_generate_next_search(
                        all_scraped_data, original_query, current_iteration, search_strategy
                    )
                    
                    if not should_continue:
                        logger.info("✅ AI: Confident in current information, stopping search")
                        break
                    
                    if not next_search:
                        logger.info("❌ AI: No more search terms generated, stopping")
                        break
                    
                    search_term = next_search
                
                logger.info(f"🔍 Searching with term: '{search_term}'")
                
                # Record this iteration
                iteration_info = {
                    "iteration": current_iteration,
                    "search_term": search_term,
                    "urls_found": 0,
                    "urls_scraped": 0
                }
                
                # Perform search
                logger.info("🌐 Performing web search...")
                search_results = scraper.search_duckduckgo(search_term, max_results=3)
                logger.info(f"✅ Found {len(search_results)} search results")
                iteration_info["urls_found"] = len(search_results)
                
                if not search_results:
                    logger.info("❌ No search results found, stopping")
                    break
                
                # Scrape URLs from this iteration
                iteration_scraped_data = []
                for i, result in enumerate(search_results):
                    if len(session.visited_urls) >= session.max_urls:
                        break
                    
                    url = result['url']
                    title = result.get('title', 'No title')
                    logger.info(f"📄 Scraping URL {i+1}/{len(search_results)}: {title}")
                    logger.info(f"🔗 URL: {url}")
                    
                    try:
                        scraped = scraper.scrape_url_simple(url)
                        if scraped and scraped['content']:
                            logger.info(f"✅ Successfully scraped: '{scraped['title']}' ({len(scraped['content'])} characters)")
                            iteration_scraped_data.append(scraped)
                            all_scraped_data.append(scraped)
                            session.visited_urls.append(url)
                            iteration_info["urls_scraped"] += 1
                            
                            # Update session in database
                            db.update_session(session)
                            
                    except Exception as e:
                        logger.error(f"❌ Failed to scrape {url}: {e}")
                        continue
                
                # Ingest content from this iteration
                if iteration_scraped_data:
                    logger.info(f"🧠 Ingesting {len(iteration_scraped_data)} pages into Brain...")
                    await self._ingest_content(session.scout_id, iteration_scraped_data, web_session_id)
                    logger.info(f"✅ Successfully ingested content into Brain")
                
                # Save iteration info
                session.iterations.append(iteration_info)
                db.update_session(session)
                
                logger.info(f"=== Completed iteration {current_iteration} ===")
                logger.info(f"  - Search term: {search_term}")
                logger.info(f"  - URLs found: {iteration_info['urls_found']}")
                logger.info(f"  - URLs scraped: {iteration_info['urls_scraped']}")
                logger.info(f"  - Total URLs so far: {len(session.visited_urls)}")
                
                current_iteration += 1
            
            # Generate final summary
            logger.info("🤖 AI: Generating final summary of all collected information...")
            final_summary = ollama.generate_final_summary(all_scraped_data, original_query)
            if final_summary:
                session.ai_summary = final_summary
                logger.info(f"✅ AI: Generated comprehensive summary")
            else:
                logger.warning("Failed to generate final summary")
            
            # Step 3: Mark as completed
            session.status = ScoutStatus.COMPLETED
            session.completed_at = datetime.now()
            db.update_session(session)
            
            logger.info(f"Scouting session {session.scout_id} completed successfully after {current_iteration-1} iterations")
            
        except Exception as e:
            logger.error(f"Error in scouting process: {e}")
            session.status = ScoutStatus.FAILED
            session.error_message = str(e)
            db.update_session(session)
            raise
    
    async def _fallback_scout_process(self, session: ScoutSession, web_session_id: str = None):
        """Fallback scouting process without AI optimization."""
        try:
            # Create a logger for this session
            import logging
            logger_name = f"scout_{web_session_id}" if web_session_id else f"scout_{session.scout_id}"
            logger = logging.getLogger(logger_name)
            
            # Create a new scraper instance with the logger
            from simple_scraper import SimpleWebScraper
            scraper = SimpleWebScraper(logger=logger)
            
            # Step 1: Search for URLs
            logger.info(f"Searching for URLs related to: {session.search_term}")
            search_results = scraper.search_duckduckgo(
                session.search_term, 
                max_results=session.max_urls
            )
            
            logger.info(f"Found {len(search_results)} search results")
            
            if not search_results:
                raise Exception("No search results found")
            
            # Step 2: Scrape URLs
            scraped_data = []
            for i, result in enumerate(search_results):
                if len(session.visited_urls) >= session.max_urls:
                    break
                
                url = result['url']
                title = result.get('title', 'No title')
                logger.info(f"Scraping URL {i+1}/{len(search_results)}: {title} -> {url}")
                
                try:
                    scraped = scraper.scrape_url_simple(url)
                    if scraped and scraped['content']:
                        logger.info(f"Successfully scraped: {scraped['title']} ({len(scraped['content'])} characters)")
                        scraped_data.append(scraped)
                        session.visited_urls.append(url)
                        
                        # Update session in database
                        db.update_session(session)
                        
                except Exception as e:
                    logger.error(f"Failed to scrape {url}: {e}")
                    continue
            
            # Step 3: Process and ingest content
            if scraped_data:
                logger.info(f"Ingesting {len(scraped_data)} pages into Brain")
                await self._ingest_content(session.scout_id, scraped_data, web_session_id)
            else:
                logger.warning("No content to ingest - all scraping attempts failed")
            
            # Step 4: Mark as completed
            session.status = ScoutStatus.COMPLETED
            session.completed_at = datetime.now()
            db.update_session(session)
            
            logger.info(f"Scouting session {session.scout_id} completed successfully")
            
        except Exception as e:
            logger.error(f"Error in scouting process: {e}")
            session.status = ScoutStatus.FAILED
            session.error_message = str(e)
            db.update_session(session)
            raise
    
    async def _ingest_content(self, scout_id: str, scraped_data: List[Dict[str, Any]], web_session_id: str = None):
        """Ingest scraped content into Brain."""
        # Create a logger for this session
        import logging
        # Use web_session_id for logging if provided, otherwise use scout_id
        logger_name = f"scout_{web_session_id}" if web_session_id else f"scout_{scout_id}"
        logger = logging.getLogger(logger_name)
        
        # Create a new scraper instance with the logger
        from simple_scraper import SimpleWebScraper
        scraper = SimpleWebScraper(logger=logger)
        
        for data in scraped_data:
            # Chunk the content
            chunks = scraper.chunk_content(data['content'])
            logger.info(f"Processing {data['title']} into {len(chunks)} chunks")
            
            # Ingest each chunk
            for i, chunk in enumerate(chunks):
                metadata = {
                    'url': data['url'],
                    'title': data['title'],
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'timestamp': data['timestamp']
                }
                
                success = brain_client.ingest_content(scout_id, chunk, metadata)
                if success:
                    logger.debug(f"Ingested chunk {i+1}/{len(chunks)} for {data['title']}")
                else:
                    logger.error(f"Failed to ingest chunk {i+1}/{len(chunks)} for {data['title']}")
                if not success:
                    logger.error(f"Failed to ingest chunk {i} from {data['url']}")
    
    def get_session(self, scout_id: str) -> Optional[ScoutSession]:
        """Get a scout session by ID."""
        return db.get_session(scout_id)
    
    def list_sessions(self, limit: int = 100) -> List[ScoutSession]:
        """List all scout sessions."""
        return db.list_sessions(limit)
    
    def delete_session(self, scout_id: str) -> bool:
        """Delete a scout session and its Brain collection."""
        # Delete from Brain
        collection_id = f"scout_{scout_id}"
        brain_client.delete_collection(collection_id)
        
        # Delete from database
        return db.delete_session(scout_id)
    
    def get_session_urls(self, scout_id: str) -> List[str]:
        """Get all URLs visited in a scout session."""
        session = db.get_session(scout_id)
        return session.visited_urls if session else []
    
    def get_summary(self, scout_id: str, question: str = None) -> Optional[Dict[str, Any]]:
        """Get a summary for a scout session from Brain."""
        response = brain_client.get_summary(scout_id, question)
        if response:
            return {
                'scout_id': scout_id,
                'summary': response.answer,
                'sources': response.sources,
                'metadata': response.metadata,
                'generated_at': datetime.now()
            }
        return None
    
    def stop_session(self, scout_id: str) -> bool:
        """Stop an active scout session."""
        if scout_id in self.active_sessions:
            task = self.active_sessions[scout_id]
            task.cancel()
            del self.active_sessions[scout_id]
            
            # Update session status
            session = db.get_session(scout_id)
            if session:
                session.status = ScoutStatus.STOPPED
                session.error_message = "Session stopped by user"
                db.update_session(session)
            
            return True
        return False
    
    def health_check(self) -> Dict[str, Any]:
        """Perform health check of all components."""
        return {
            'database': True,  # SQLite is always available
            'brain_api': brain_client.health_check(),
            'active_sessions': len(self.active_sessions)
        }

# Global service instance
scout_service = ScoutService() 