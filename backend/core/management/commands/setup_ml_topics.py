from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import MLTopic, MLResource

class Command(BaseCommand):
    help = 'Setup default ML topics and resources'

    def add_arguments(self, parser):
        parser.add_argument('--user', type=str, help='Username to create topics for')

    def handle(self, *args, **options):
        username = options.get('user')
        if not username:
            self.stdout.write(self.style.ERROR('Please provide a username with --user'))
            return

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'User {username} does not exist'))
            return

        topics_data = [
            {
                'name': 'Linear Algebra',
                'description': 'Vectors, matrices, and linear transformations',
                'resources': [
                    {'name': 'Khan Academy Linear Algebra', 'url': 'https://www.khanacademy.org/math/linear-algebra'},
                    {'name': '3Blue1Brown Essence of Linear Algebra', 'url': 'https://www.youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab'},
                ]
            },
            {
                'name': 'Statistics & Probability',
                'description': 'Statistical concepts and probability theory',
                'resources': [
                    {'name': 'Think Stats Book', 'url': 'https://greenteapress.com/thinkstats/'},
                    {'name': 'StatQuest YouTube Channel', 'url': 'https://www.youtube.com/c/joshstarmer'},
                ]
            },
            {
                'name': 'Python for ML',
                'description': 'Python programming for machine learning',
                'resources': [
                    {'name': 'Python Crash Course', 'url': 'https://nostarch.com/pythoncrashcourse2e'},
                    {'name': 'NumPy & Pandas Tutorial', 'url': 'https://pandas.pydata.org/docs/getting_started/'},
                    {'name': 'Matplotlib & Seaborn', 'url': 'https://matplotlib.org/stable/tutorials/index.html'},
                ]
            },
            {
                'name': 'Supervised Learning',
                'description': 'Learning from labeled data',
                'resources': [
                    {'name': 'Linear Regression', 'url': 'https://scikit-learn.org/stable/modules/linear_model.html'},
                    {'name': 'Logistic Regression', 'url': 'https://scikit-learn.org/stable/modules/linear_model.html#logistic-regression'},
                    {'name': 'Decision Trees & Random Forest', 'url': 'https://scikit-learn.org/stable/modules/tree.html'},
                    {'name': 'Support Vector Machines', 'url': 'https://scikit-learn.org/stable/modules/svm.html'},
                ]
            },
            {
                'name': 'Unsupervised Learning',
                'description': 'Finding patterns in unlabeled data',
                'resources': [
                    {'name': 'K-Means Clustering', 'url': 'https://scikit-learn.org/stable/modules/clustering.html'},
                    {'name': 'Hierarchical Clustering', 'url': 'https://scikit-learn.org/stable/modules/clustering.html#hierarchical-clustering'},
                    {'name': 'PCA & Dimensionality Reduction', 'url': 'https://scikit-learn.org/stable/modules/decomposition.html'},
                ]
            },
            {
                'name': 'Deep Learning',
                'description': 'Neural networks and deep learning',
                'resources': [
                    {'name': 'Neural Networks Basics', 'url': 'https://www.deeplearningbook.org/'},
                    {'name': 'Backpropagation', 'url': 'https://www.deeplearningbook.org/contents/mlp.html'},
                    {'name': 'TensorFlow/PyTorch', 'url': 'https://www.tensorflow.org/tutorials'},
                ]
            },
            {
                'name': 'Computer Vision',
                'description': 'Image processing and computer vision',
                'resources': [
                    {'name': 'CNN Fundamentals', 'url': 'https://cs231n.github.io/'},
                    {'name': 'Image Classification', 'url': 'https://www.tensorflow.org/tutorials/images/classification'},
                    {'name': 'Object Detection', 'url': 'https://www.tensorflow.org/hub/tutorials/object_detection'},
                ]
            },
            {
                'name': 'Natural Language Processing',
                'description': 'Processing and understanding text',
                'resources': [
                    {'name': 'Text Preprocessing', 'url': 'https://www.nltk.org/'},
                    {'name': 'Word Embeddings', 'url': 'https://www.tensorflow.org/tutorials/text/word_embeddings'},
                    {'name': 'Transformers & BERT', 'url': 'https://huggingface.co/transformers/'},
                ]
            },
            {
                'name': 'MLOps & Deployment',
                'description': 'Deploying and maintaining ML models',
                'resources': [
                    {'name': 'Model Deployment', 'url': 'https://www.tensorflow.org/tfx/guide/serving'},
                    {'name': 'Docker & Kubernetes', 'url': 'https://kubernetes.io/docs/tutorials/'},
                    {'name': 'Model Monitoring', 'url': 'https://www.tensorflow.org/tfx/guide/monitoring'},
                ]
            },
        ]

        for topic_data in topics_data:
            topic, created = MLTopic.objects.get_or_create(
                name=topic_data['name'],
                user=user,
                defaults={'description': topic_data['description']}
            )
            
            if created:
                self.stdout.write(f'Created topic: {topic.name}')
                
                for resource_data in topic_data['resources']:
                    MLResource.objects.create(
                        topic=topic,
                        name=resource_data['name'],
                        url=resource_data['url']
                    )
                    self.stdout.write(f'  Added resource: {resource_data["name"]}')
            else:
                self.stdout.write(f'Topic already exists: {topic.name}')

        self.stdout.write(self.style.SUCCESS('Successfully setup ML topics and resources'))