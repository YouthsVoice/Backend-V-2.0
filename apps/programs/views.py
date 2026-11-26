from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
import random
from django.utils.text import slugify

from .models import Program
from .serializers import ProgramSerializer


class ProgramViewSet(viewsets.ModelViewSet):

    queryset = Program.objects.all()
    serializer_class = ProgramSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"


class LatestProgramsAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):
        programs = Program.objects.all()[:4]

        serializer = ProgramSerializer(
            programs,
            many=True
        )

        return Response(serializer.data)

def get_program_stories(program):
    """
    Returns valid stories belonging to a program.
    Each story gets a unique public slug using its program slug.
    """
    stories = []

    for index, story in enumerate(program.stories or []):
        if not isinstance(story, dict):
            continue

        story_slug = slugify(
            story.get("slug") or story.get("title") or f"story-{index + 1}"
        )

        if not story_slug:
            continue

        public_slug = slugify(f"{program.slug}-{story_slug}")

        stories.append({
            "slug": public_slug,
            "title": story.get("title", ""),
            "description": story.get("description", ""),
            "content": story.get("content", ""),
            "image": story.get("image", ""),
            "author": story.get("author", ""),
            "role": story.get("role", ""),
            "program_name": program.title,
            "program_slug": program.slug,
        })

    return stories


def get_story_excerpt(story, word_limit=28):
    """
    Creates a short description for story cards.
    """
    description = story.get("description") or story.get("content") or ""
    words = description.split()

    if len(words) <= word_limit:
        return description

    return " ".join(words[:word_limit]) + "..."


def serialize_story_card(story):
    """
    Fields needed by featured and all-stories pages.
    """
    return {
        "slug": story["slug"],
        "title": story["title"],
        "description": get_story_excerpt(story),
        "image": story["image"],
        "author": story["author"],
        "role": story["role"],
        "program_name": story["program_name"],
        "program_slug": story["program_slug"],
    }


class FeaturedStoriesAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        programs = Program.objects.all()

        # Only select programs that actually contain stories.
        eligible_programs = []

        for program in programs:
          
          stories = get_program_stories(program)

          if stories:
              eligible_programs.append((program, stories))
        # Select up to 3 different programs.
        selected_programs = random.sample(
            eligible_programs,
            min(3, len(eligible_programs))
        )

        featured_stories = []

        # Select one random story from each selected program.
        for program, stories in selected_programs:
            story = random.choice(stories)
            featured_stories.append(serialize_story_card(story))

        return Response(featured_stories)


class AllStoriesAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        programs = Program.objects.all()

        all_stories = []

        for program in programs:
            stories = get_program_stories(program)

            for story in stories:
                all_stories.append(serialize_story_card(story))

        return Response(all_stories)


class StoryDetailAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug):
        programs = Program.objects.all()

        for program in programs:
            stories = get_program_stories(program)

            for story in stories:
                if story["slug"] == slug:
                    return Response(story)

        return Response(
            {"detail": "Story not found."},
            status=404
        )