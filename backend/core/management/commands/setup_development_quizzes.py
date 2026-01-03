from django.core.management.base import BaseCommand
from core.models import DevelopmentTopic, DevelopmentResource, DevelopmentQuiz, DevelopmentQuizQuestion

class Command(BaseCommand):
    help = 'Set up comprehensive Development quizzes for all topics and resources'

    def handle(self, *args, **options):
        # Get all Development topics
        topics = DevelopmentTopic.objects.all()
        
        for topic in topics:
            self.stdout.write(f"Setting up quizzes for topic: {topic.name}")
            
            # Create resource quizzes for each resource in the topic
            resources = topic.resources.all()
            for resource in resources:
                if not hasattr(resource, 'resource_quiz'):
                    # Create resource quiz
                    quiz = DevelopmentQuiz.objects.create(
                        title=f"{resource.name} Quiz",
                        description=f"Test your knowledge of {resource.name}",
                        quiz_type='resource',
                        resource=resource,
                        pass_percentage=70
                    )
                    
                    # Add sample questions based on resource name
                    if 'HTML' in resource.name:
                        questions_data = [
                            {
                                'question': 'What does HTML stand for?',
                                'options': ['HyperText Markup Language', 'High Tech Modern Language', 'Home Tool Markup Language', 'Hyperlink and Text Markup Language'],
                                'correct': 'A'
                            },
                            {
                                'question': 'Which HTML tag is used for the largest heading?',
                                'options': ['<h6>', '<h1>', '<heading>', '<header>'],
                                'correct': 'B'
                            },
                            {
                                'question': 'What is the correct HTML element for inserting a line break?',
                                'options': ['<break>', '<lb>', '<br>', '<newline>'],
                                'correct': 'C'
                            }
                        ]
                    elif 'CSS' in resource.name:
                        questions_data = [
                            {
                                'question': 'What does CSS stand for?',
                                'options': ['Creative Style Sheets', 'Cascading Style Sheets', 'Computer Style Sheets', 'Colorful Style Sheets'],
                                'correct': 'B'
                            },
                            {
                                'question': 'Which property is used to change the background color?',
                                'options': ['color', 'bgcolor', 'background-color', 'background'],
                                'correct': 'C'
                            },
                            {
                                'question': 'How do you select an element with id "demo"?',
                                'options': ['.demo', '#demo', 'demo', '*demo'],
                                'correct': 'B'
                            }
                        ]
                    elif 'JavaScript' in resource.name:
                        questions_data = [
                            {
                                'question': 'Which method is used to write HTML output in JavaScript?',
                                'options': ['document.write()', 'document.output()', 'document.print()', 'document.display()'],
                                'correct': 'A'
                            },
                            {
                                'question': 'How do you declare a JavaScript variable?',
                                'options': ['variable carName;', 'var carName;', 'v carName;', 'declare carName;'],
                                'correct': 'B'
                            },
                            {
                                'question': 'Which operator is used to assign a value to a variable?',
                                'options': ['*', '=', '-', 'x'],
                                'correct': 'B'
                            }
                        ]
                    elif 'React' in resource.name:
                        questions_data = [
                            {
                                'question': 'What is React?',
                                'options': ['A JavaScript library', 'A database', 'A web server', 'An operating system'],
                                'correct': 'A'
                            },
                            {
                                'question': 'What is JSX?',
                                'options': ['JavaScript XML', 'Java Syntax Extension', 'JSON XML', 'JavaScript Extension'],
                                'correct': 'A'
                            },
                            {
                                'question': 'Which method is used to render React elements?',
                                'options': ['ReactDOM.render()', 'React.render()', 'render()', 'display()'],
                                'correct': 'A'
                            }
                        ]
                    elif 'Node' in resource.name:
                        questions_data = [
                            {
                                'question': 'What is Node.js?',
                                'options': ['A browser', 'A JavaScript runtime', 'A database', 'A web framework'],
                                'correct': 'B'
                            },
                            {
                                'question': 'Which command is used to install packages in Node.js?',
                                'options': ['npm install', 'node install', 'install npm', 'get package'],
                                'correct': 'A'
                            },
                            {
                                'question': 'What file contains Node.js project metadata?',
                                'options': ['node.json', 'package.json', 'project.json', 'meta.json'],
                                'correct': 'B'
                            }
                        ]
                    elif 'Python' in resource.name:
                        questions_data = [
                            {
                                'question': 'Which keyword is used to define a function in Python?',
                                'options': ['function', 'def', 'func', 'define'],
                                'correct': 'B'
                            },
                            {
                                'question': 'What is the correct file extension for Python files?',
                                'options': ['.pyth', '.pt', '.py', '.python'],
                                'correct': 'C'
                            },
                            {
                                'question': 'Which operator is used for exponentiation in Python?',
                                'options': ['^', '**', 'exp', 'pow'],
                                'correct': 'B'
                            }
                        ]
                    elif 'Django' in resource.name:
                        questions_data = [
                            {
                                'question': 'What is Django?',
                                'options': ['A Python web framework', 'A database', 'A JavaScript library', 'A web server'],
                                'correct': 'A'
                            },
                            {
                                'question': 'Which command creates a new Django project?',
                                'options': ['django-admin startproject', 'django create project', 'python startproject', 'manage.py startproject'],
                                'correct': 'A'
                            },
                            {
                                'question': 'What is the Django ORM used for?',
                                'options': ['Object Relational Mapping', 'Online Resource Management', 'Operational Risk Management', 'Object Resource Manager'],
                                'correct': 'A'
                            }
                        ]
                    else:
                        # Generic questions for other resources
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
                        DevelopmentQuizQuestion.objects.create(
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
            if not DevelopmentQuiz.objects.filter(topic=topic, quiz_type='topic').exists():
                topic_quiz = DevelopmentQuiz.objects.create(
                    title=f"{topic.name} Final Assessment",
                    description=f"Final assessment covering all concepts in {topic.name}",
                    quiz_type='topic',
                    topic=topic,
                    pass_percentage=75
                )
                
                # Add comprehensive topic questions
                if 'Frontend' in topic.name:
                    topic_questions = [
                        {
                            'question': 'What are the three core technologies of frontend development?',
                            'options': ['HTML, CSS, JavaScript', 'React, Vue, Angular', 'Node, Express, MongoDB', 'Python, Django, Flask'],
                            'correct': 'A'
                        },
                        {
                            'question': 'Which CSS property is used for responsive design?',
                            'options': ['display', 'position', 'media-query', 'flex'],
                            'correct': 'C'
                        },
                        {
                            'question': 'What is the purpose of a JavaScript framework?',
                            'options': ['Database management', 'Server configuration', 'UI development', 'Network security'],
                            'correct': 'C'
                        },
                        {
                            'question': 'Which HTML5 element is used for navigation?',
                            'options': ['<nav>', '<menu>', '<navigation>', '<links>'],
                            'correct': 'A'
                        },
                        {
                            'question': 'What is the box model in CSS?',
                            'options': ['A design pattern', 'Content, padding, border, margin', 'A layout system', 'A color scheme'],
                            'correct': 'B'
                        }
                    ]
                elif 'Backend' in topic.name:
                    topic_questions = [
                        {
                            'question': 'What is the primary role of backend development?',
                            'options': ['User interface design', 'Server-side logic', 'Database design only', 'Frontend styling'],
                            'correct': 'B'
                        },
                        {
                            'question': 'Which HTTP method is used to retrieve data?',
                            'options': ['POST', 'PUT', 'GET', 'DELETE'],
                            'correct': 'C'
                        },
                        {
                            'question': 'What is an API?',
                            'options': ['Application Programming Interface', 'Advanced Programming Integration', 'Automated Process Integration', 'Application Process Interface'],
                            'correct': 'A'
                        },
                        {
                            'question': 'Which database type stores data in tables?',
                            'options': ['NoSQL', 'Graph', 'Relational', 'Document'],
                            'correct': 'C'
                        },
                        {
                            'question': 'What is middleware in web development?',
                            'options': ['Database layer', 'Software between OS and applications', 'Frontend framework', 'Testing tool'],
                            'correct': 'B'
                        }
                    ]
                else:
                    # Generic topic questions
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
                            'question': f"What are the best practices for {topic.name}?",
                            'options': ['Practice A', 'Practice B', 'Practice C', 'All practices'],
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
                    DevelopmentQuizQuestion.objects.create(
                        quiz=topic_quiz,
                        question_text=q_data['question'],
                        option_a=q_data['options'][0],
                        option_b=q_data['options'][1],
                        option_c=q_data['options'][2],
                        option_d=q_data['options'][3],
                        correct_answer=q_data['correct']
                    )
                
                self.stdout.write(f"  Created topic quiz: {topic_quiz.title}")
        
        self.stdout.write(self.style.SUCCESS('Successfully set up comprehensive Development quizzes!'))