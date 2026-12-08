"""LinkedIn post generator and single-pass revision helper."""

from src.generation.llm_router import LLMRouter
from src.generation.schemas import LinkedInPostDraft
from src.generation.prompts import WRITER_SYSTEM_PROMPT, build_writer_prompt
from src.research.schemas import ResearchBundle


class PostGenerator:
    """Generates and revises structured LinkedIn post drafts."""

    def __init__(self, router: LLMRouter | None = None) -> None:
        self.router = router or LLMRouter()

    def generate(self, bundle: ResearchBundle) -> tuple[LinkedInPostDraft, str]:
        """Generate an initial LinkedInPostDraft from a ResearchBundle."""
        user_prompt = build_writer_prompt(bundle)
        return self.router.generate_structured(
            system_prompt=WRITER_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=LinkedInPostDraft,
            temperature=0.5,
        )

    def revise(
        self,
        bundle: ResearchBundle,
        previous_draft: LinkedInPostDraft,
        feedback: str,
    ) -> tuple[LinkedInPostDraft, str]:
        """Revise a draft once using Critic feedback."""
        user_prompt = (
            f"{build_writer_prompt(bundle)}\n\n"
            f"Previous Draft:\n{previous_draft.render_full_post()}\n\n"
            f"Editor Feedback to Fix:\n{feedback}"
        )
        return self.router.generate_structured(
            system_prompt=WRITER_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=LinkedInPostDraft,
            temperature=0.3,
        )