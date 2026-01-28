import asyncio
from typing import List, Optional
from openai import AsyncOpenAI
from rich.console import Console
from rich.progress import Progress

from config import Config
from models import WorklogEntry, CommentEntry, AnalysisResult

console = Console()

class OpenAIAnalyzer:
    """Analyzes worklog comments using OpenAI API."""
    
    def __init__(self):
        self.config = Config()
        self.client = AsyncOpenAI(api_key=self.config.OPENAI_API_KEY)
    
    async def analyze_comment_quality(self, comment: str, time_spent: str) -> AnalysisResult:
        """Analyze the quality of a worklog comment and time appropriateness."""
        
        if not comment or comment.strip() == "":
            return AnalysisResult(
                quality_score=0.0,
                is_descriptive=False,
                is_vague=True,
                time_appropriateness="unknown",
                reasoning="No comment provided"
            )
        
        prompt = f"""
        Analyze this worklog comment and assess its quality and time appropriateness:
        
        Comment: "{comment}"
        Time Spent: {time_spent}
        
        Please provide your analysis in the following JSON format:
        {{
            "quality_score": <float between 0-10>,
            "is_descriptive": <boolean>,
            "is_vague": <boolean>,
            "time_appropriateness": "<appropriate|inflated|deflated|unknown>",
            "reasoning": "<detailed explanation>"
        }}
        
        Criteria for scoring:
        - Quality Score (0-10): 
          * 0-2: No comment or meaningless text
          * 3-4: Very vague, minimal information
          * 5-6: Somewhat descriptive but lacks detail
          * 7-8: Good description with clear details
          * 9-10: Excellent, comprehensive description
        
        - Descriptive: Contains specific details about what was done
        - Vague: Generic phrases like "worked on", "fixed", "updated" without specifics
        - Time Appropriateness: Based on comment detail level vs time spent
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing worklog comments for quality and time tracking accuracy. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            
            return AnalysisResult(
                quality_score=float(result["quality_score"]),
                is_descriptive=bool(result["is_descriptive"]),
                is_vague=bool(result["is_vague"]),
                time_appropriateness=result["time_appropriateness"],
                reasoning=result["reasoning"]
            )
            
        except Exception as e:
            console.print(f"[red]Error analyzing comment: {e}[/red]")
            return AnalysisResult(
                quality_score=5.0,
                is_descriptive=False,
                is_vague=True,
                time_appropriateness="unknown",
                reasoning=f"Analysis failed: {str(e)}"
            )
    
    async def analyze_worklogs(self, worklogs: List[WorklogEntry]) -> List[tuple[WorklogEntry, AnalysisResult]]:
        """Analyze all worklogs and return results with analysis."""
        
        results = []
        
        with Progress() as progress:
            task = progress.add_task("[green]Analyzing worklogs...", total=len(worklogs))
            
            for worklog in worklogs:
                analysis = await self.analyze_comment_quality(
                    worklog.comment or "",
                    worklog.time_spent
                )
                results.append((worklog, analysis))
                progress.update(task, advance=1)
        
        console.print(f"[green]Analyzed {len(results)} worklogs[/green]")
        return results
    
    async def analyze_comments(self, comments: List[CommentEntry]) -> List[tuple[CommentEntry, AnalysisResult]]:
        """Analyze all comments and return results with analysis."""
        
        results = []
        
        with Progress() as progress:
            task = progress.add_task("[green]Analyzing comments...", total=len(comments))
            
            for comment in comments:
                analysis = await self.analyze_comment_quality(
                    comment.body or "",
                    "unknown"  # Comments don't have time spent
                )
                results.append((comment, analysis))
                progress.update(task, advance=1)
        
        console.print(f"[green]Analyzed {len(results)} comments[/green]")
        return results
