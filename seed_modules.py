"""
Windows-compatible seed script.
Place this file in your janvigyan project root (same folder as manage.py), then run:
    python seed_modules.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'janvigyan.settings')
django.setup()

from tracker.models import Module

Module.objects.all().delete()
print("Old modules cleared.\n")

MODULES = [
    dict(week_number=1, title='Orientation & Content Creation Foundations',
        description='Introduction to the program, understanding the internet and social media landscape. Research tools, techniques, reliable sources, fact-checking, and journalistic writing.',
        reading_material='Day 1 - Friday 24 Apr\n- Introduction to the program\n- Understanding the Internet\n- Social Media Landscape\n\nDay 2 - Saturday 25 Apr\n- How to Research\n- Tools, Techniques & Reliable Sources\n- Fact Checking\n- Journalistic Writing',
        resources='Homework:\n- Create your account on different social media platforms\n- Make posts with your writing and follow each other\n- Attempt a small researched script'),
    dict(week_number=2, title='Creative Writing & Scripting',
        description='How to convert research into writing. Creative writing and scripting for videos, visuals, and different mediums. Writing for social media and debunking unscientific claims.',
        reading_material='Day 1 - Friday 01 May\n- How to convert your research to writing\n- Creative writing and scripting\n- Writing for videos / visuals / mediums\n- Q&A\n\nDay 2 - Saturday 02 May\n- Writing for Social Media\n- Myth / unscientific claims debunking\n- Planning, scripting, refining your script',
        resources='Homework:\n- Perfect your script, refine it and submit'),
    dict(week_number=3, title='Production, Presentation & Editing Basics',
        description='How to produce your video - presentation, shooting and lighting. Basics of poster and video editing, editing software, and edit styles.',
        reading_material='Day 1 - Friday 08 May\n- How to produce your video\n- Presentation matters\n- Shooting and lighting\n\nDay 2 - Saturday 09 May\n- Basics of editing\n- Editing softwares\n- Edit styles',
        resources='Tools: CapCut, VN Editor, Canva\nHomework:\n- Shoot your video and edit it'),
    dict(week_number=4, title='Advanced Editing & Post Production',
        description='Perfecting editing for different platforms. Post production and democratic engagement - how to post, collaborative approaches, and driving engagement.',
        reading_material='Day 1 - Friday 15 May\n- Q&A and live examples\n- Perfecting editing\n- How to edit for different platforms\n\nDay 2 - Saturday 16 May\n- How to post on different platforms\n- Collaborative approaches to engagement\n- How to drive engagement',
        resources='Homework:\n- Include the feedback and perfect your video\n- Post your video\n- Engage with each other on the platforms'),
    dict(week_number=5, title='Social Media Content Creation & Online Safety',
        description='Guest speaker session on content creation and social media. Understanding online safety and guided topic selection for Video 2.',
        reading_material='Day 1 - Friday 22 May\n- Guest Speaker on content creation and social media\n- Q&A\n\nDay 2 - Saturday 23 May\n- Understanding Online Safety\n- Guided topic selection for next video',
        resources='Homework:\n- Work on Video 2 with assigned mentors\n- Post your video before next class'),
    dict(week_number=6, title='Democratic Participation & Social Media Analytics',
        description='How to see the world around us. Picking topics for social media. Reading analytics, understanding algorithms, and the changing social media landscape.',
        reading_material='Day 1 - Friday 29 May\n- How do we see the world around us\n- Picking up topics for social media\n- How images, text, and other formats work on social media\n\nDay 2 - Saturday 30 May\n- How to read social media analytics\n- Understanding social media algorithms\n- Changing social media landscape and content creation',
        resources='Homework:\n- Work on Video 3 with mentors\n- Pick a new topic and report weekly engagement'),
    dict(week_number=7, title='Fighting Patriarchy & Platform-Specific Content',
        description='How to create gender-sensitive content on social media. Content creation for different platforms - needs and differences.',
        reading_material='Day 1 - Friday 05 Jun\n- Fighting Patriarchy on social media\n- How to create gender sensitive content\n- Q&A\n\nDay 2 - Saturday 06 Jun\n- Creating for different platforms\n- Content creation differences and needs\n- Q&A',
        resources='Homework:\n- Video 4 - Create a gender sensitive, fighting patriarchy video'),
    dict(week_number=8, title='Science Communication & Program Wrap-up',
        description='Debunking myths, fact-checking, and science communication on social media. Final testimonials, Q&A, and last day engagements.',
        reading_material='Day 1 - Friday 12 Jun\n- Science Communication on Social Media\n- Debunking myths - how and why\n- Fact checking\n\nDay 2 - Saturday 13 Jun\n- Testimonials\n- Q&A\n- Last day engagements',
        resources='Homework:\n- Video 5 - Make a science based video (debunking, explainer, or any other style)'),
]

for data in MODULES:
    m = Module.objects.create(**data)
    print("Week {}: {}".format(m.week_number, m.title))

print("\nDone - {} modules created.".format(Module.objects.count()))