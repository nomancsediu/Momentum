from django.core.management.base import BaseCommand
from core.models import MLTopic, MLResource, MLQuiz, MLQuizQuestion

class Command(BaseCommand):
    help = 'Set up comprehensive ML quizzes for all topics and resources'

    def handle(self, *args, **options):
        # Get all ML topics
        topics = MLTopic.objects.all()
        
        for topic in topics:
            self.stdout.write(f"Setting up quizzes for topic: {topic.name}")
            
            # Create resource quizzes for each resource in the topic
            resources = topic.resources.all()
            for resource in resources:
                if not hasattr(resource, 'resource_quiz'):
                    # Create resource quiz
                    quiz = MLQuiz.objects.create(
                        title=f"{resource.name} Quiz",
                        description=f"Test your knowledge of {resource.name}",
                        quiz_type='resource',
                        resource=resource,
                        pass_percentage=70
                    )
                    
                    # Add sample questions
                    questions_data = [
                        {
                            'question': f"What is the main concept covered in {resource.name}?",
                            'options': ['Concept A', 'Concept B', 'Concept C', 'Concept D'],
                            'correct': 'A'
                        },
                        {
                            'question': f"Which technique is most important in {resource.name}?",
                            'options': ['Technique 1', 'Technique 2', 'Technique 3', 'Technique 4'],
                            'correct': 'B'
                        },
                        {
                            'question': f"What is the key benefit of {resource.name}?",
                            'options': ['Benefit A', 'Benefit B', 'Benefit C', 'Benefit D'],
                            'correct': 'C'
                        }
                    ]
                    
                    for q_data in questions_data:
                        MLQuizQuestion.objects.create(
                            quiz=quiz,
                            question_text=q_data['question'],
                            option_a=q_data['options'][0],
                            option_b=q_data['options'][1],
                            option_c=q_data['options'][2],
                            option_d=q_data['options'][3],
                            correct_answer=q_data['correct']
                        )
                    
                    self.stdout.write(f"  Created resource quiz: {quiz.title}")
            
            # Create topic final quiz
            if not MLQuiz.objects.filter(topic=topic, quiz_type='topic').exists():
                topic_quiz = MLQuiz.objects.create(
                    title=f"{topic.name} Final Assessment",
                    description=f"Final assessment covering all concepts in {topic.name}",
                    quiz_type='topic',
                    topic=topic,
                    pass_percentage=75
                )
                
                # Add comprehensive topic questions
                topic_questions = [
                    {
                        'question': f"What are the core principles of {topic.name}?",
                        'options': ['Principles A & B', 'Principles C & D', 'Principles E & F', 'All of the above'],
                        'correct': 'D'
                    },
                    {
                        'question': f"How do you apply {topic.name} in real-world scenarios?",
                        'options': ['Method 1', 'Method 2', 'Method 3', 'All methods'],
                        'correct': 'D'
                    },
                    {
                        'question': f"What are the limitations of {topic.name}?",
                        'options': ['Limitation A', 'Limitation B', 'Limitation C', 'All limitations'],
                        'correct': 'D'
                    },
                    {
                        'question': f"Which tools are commonly used with {topic.name}?",
                        'options': ['Tool A', 'Tool B', 'Tool C', 'All tools'],
                        'correct': 'D'
                    },
                    {
                        'question': f"What is the future of {topic.name}?",
                        'options': ['Future A', 'Future B', 'Future C', 'All futures'],
                        'correct': 'D'
                    }
                ]
                
                for q_data in topic_questions:
                    MLQuizQuestion.objects.create(
                        quiz=topic_quiz,
                        question_text=q_data['question'],
                        option_a=q_data['options'][0],
                        option_b=q_data['options'][1],
                        option_c=q_data['options'][2],
                        option_d=q_data['options'][3],
                        correct_answer=q_data['correct']
                    )
                
                self.stdout.write(f"  Created topic quiz: {topic_quiz.title}")
        
        self.stdout.write(self.style.SUCCESS('Successfully set up comprehensive ML quizzes!'))