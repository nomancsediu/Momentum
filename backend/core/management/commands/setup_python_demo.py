from django.core.management.base import BaseCommand
from core.models import DevelopmentTopic, DevelopmentResource, DevelopmentQuiz, DevelopmentQuizQuestion

class Command(BaseCommand):
    help = 'Setup Python demo data with topics, resources, and quizzes'

    def handle(self, *args, **options):
        # Create Python Basics topic
        python_basics, created = DevelopmentTopic.objects.get_or_create(
            name="Python Basics",
            defaults={'description': 'Learn the fundamentals of Python programming'}
        )
        
        # Create resources
        resources_data = [
            {'name': 'Python Variables and Data Types', 'url': 'https://docs.python.org/3/tutorial/introduction.html'},
            {'name': 'Control Flow Statements', 'url': 'https://docs.python.org/3/tutorial/controlflow.html'},
            {'name': 'Functions in Python', 'url': 'https://docs.python.org/3/tutorial/controlflow.html#defining-functions'},
            {'name': 'Lists and Dictionaries', 'url': 'https://docs.python.org/3/tutorial/datastructures.html'},
        ]
        
        for resource_data in resources_data:
            DevelopmentResource.objects.get_or_create(
                topic=python_basics,
                name=resource_data['name'],
                defaults={'url': resource_data['url']}
            )
        
        # Create resource quizzes
        resources = python_basics.resources.all()
        
        # Quiz for Variables and Data Types
        var_quiz, created = DevelopmentQuiz.objects.get_or_create(
            resource=resources[0],
            title="Python Variables Quiz",
            defaults={'quiz_type': 'resource', 'pass_percentage': 70}
        )
        
        if created:
            questions = [
                {
                    'question_text': 'Which of the following is a valid variable name in Python?',
                    'option_a': '2variable',
                    'option_b': 'variable_2',
                    'option_c': 'variable-2',
                    'option_d': 'class',
                    'correct_answer': 'B'
                },
                {
                    'question_text': 'What is the data type of the value 3.14 in Python?',
                    'option_a': 'int',
                    'option_b': 'str',
                    'option_c': 'float',
                    'option_d': 'bool',
                    'correct_answer': 'C'
                },
                {
                    'question_text': 'How do you create a string in Python?',
                    'option_a': 'Using single quotes only',
                    'option_b': 'Using double quotes only',
                    'option_c': 'Using both single and double quotes',
                    'option_d': 'Using brackets',
                    'correct_answer': 'C'
                }
            ]
            
            for q in questions:
                DevelopmentQuizQuestion.objects.create(quiz=var_quiz, **q)
        
        # Quiz for Control Flow
        control_quiz, created = DevelopmentQuiz.objects.get_or_create(
            resource=resources[1],
            title="Control Flow Quiz",
            defaults={'quiz_type': 'resource', 'pass_percentage': 70}
        )
        
        if created:
            questions = [
                {
                    'question_text': 'Which keyword is used for conditional statements in Python?',
                    'option_a': 'if',
                    'option_b': 'when',
                    'option_c': 'case',
                    'option_d': 'switch',
                    'correct_answer': 'A'
                },
                {
                    'question_text': 'What is the correct syntax for a for loop in Python?',
                    'option_a': 'for i in range(10):',
                    'option_b': 'for (i=0; i<10; i++):',
                    'option_c': 'for i to 10:',
                    'option_d': 'loop i in range(10):',
                    'correct_answer': 'A'
                },
                {
                    'question_text': 'Which statement is used to exit a loop in Python?',
                    'option_a': 'exit',
                    'option_b': 'break',
                    'option_c': 'stop',
                    'option_d': 'end',
                    'correct_answer': 'B'
                }
            ]
            
            for q in questions:
                DevelopmentQuizQuestion.objects.create(quiz=control_quiz, **q)
        
        # Quiz for Functions
        func_quiz, created = DevelopmentQuiz.objects.get_or_create(
            resource=resources[2],
            title="Python Functions Quiz",
            defaults={'quiz_type': 'resource', 'pass_percentage': 70}
        )
        
        if created:
            questions = [
                {
                    'question_text': 'How do you define a function in Python?',
                    'option_a': 'function myFunc():',
                    'option_b': 'def myFunc():',
                    'option_c': 'create myFunc():',
                    'option_d': 'func myFunc():',
                    'correct_answer': 'B'
                },
                {
                    'question_text': 'What keyword is used to return a value from a function?',
                    'option_a': 'return',
                    'option_b': 'give',
                    'option_c': 'send',
                    'option_d': 'output',
                    'correct_answer': 'A'
                },
                {
                    'question_text': 'What happens if a function doesn\'t have a return statement?',
                    'option_a': 'Error occurs',
                    'option_b': 'Returns 0',
                    'option_c': 'Returns None',
                    'option_d': 'Returns empty string',
                    'correct_answer': 'C'
                }
            ]
            
            for q in questions:
                DevelopmentQuizQuestion.objects.create(quiz=func_quiz, **q)
        
        # Quiz for Lists and Dictionaries
        data_quiz, created = DevelopmentQuiz.objects.get_or_create(
            resource=resources[3],
            title="Data Structures Quiz",
            defaults={'quiz_type': 'resource', 'pass_percentage': 70}
        )
        
        if created:
            questions = [
                {
                    'question_text': 'How do you create an empty list in Python?',
                    'option_a': 'list = {}',
                    'option_b': 'list = []',
                    'option_c': 'list = ()',
                    'option_d': 'list = ""',
                    'correct_answer': 'B'
                },
                {
                    'question_text': 'How do you access the first element of a list named "mylist"?',
                    'option_a': 'mylist[1]',
                    'option_b': 'mylist[0]',
                    'option_c': 'mylist.first()',
                    'option_d': 'mylist.get(0)',
                    'correct_answer': 'B'
                },
                {
                    'question_text': 'How do you create a dictionary in Python?',
                    'option_a': 'dict = []',
                    'option_b': 'dict = ()',
                    'option_c': 'dict = {}',
                    'option_d': 'dict = ""',
                    'correct_answer': 'C'
                }
            ]
            
            for q in questions:
                DevelopmentQuizQuestion.objects.create(quiz=data_quiz, **q)
        
        # Create topic quiz
        topic_quiz, created = DevelopmentQuiz.objects.get_or_create(
            topic=python_basics,
            title="Python Basics Final Quiz",
            defaults={'quiz_type': 'topic', 'pass_percentage': 75}
        )
        
        if created:
            questions = [
                {
                    'question_text': 'Python is a _____ programming language.',
                    'option_a': 'Compiled',
                    'option_b': 'Interpreted',
                    'option_c': 'Assembly',
                    'option_d': 'Machine',
                    'correct_answer': 'B'
                },
                {
                    'question_text': 'Which of the following is NOT a Python data type?',
                    'option_a': 'int',
                    'option_b': 'float',
                    'option_c': 'char',
                    'option_d': 'str',
                    'correct_answer': 'C'
                },
                {
                    'question_text': 'What is the output of: print(type([]))?',
                    'option_a': '<class \'list\'>',
                    'option_b': '<class \'array\'>',
                    'option_c': '<class \'dict\'>',
                    'option_d': '<class \'tuple\'>',
                    'correct_answer': 'A'
                },
                {
                    'question_text': 'Which operator is used for exponentiation in Python?',
                    'option_a': '^',
                    'option_b': '**',
                    'option_c': 'exp',
                    'option_d': 'pow',
                    'correct_answer': 'B'
                },
                {
                    'question_text': 'What is the correct way to comment a single line in Python?',
                    'option_a': '// This is a comment',
                    'option_b': '/* This is a comment */',
                    'option_c': '# This is a comment',
                    'option_d': '<!-- This is a comment -->',
                    'correct_answer': 'C'
                }
            ]
            
            for q in questions:
                DevelopmentQuizQuestion.objects.create(quiz=topic_quiz, **q)
        
        self.stdout.write(self.style.SUCCESS('Successfully created Python demo data with quizzes!'))