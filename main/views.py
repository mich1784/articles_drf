from django.shortcuts import render
from django.contrib.auth.models import User
from rest_framework import viewsets, generics, mixins, permissions
from rest_framework.decorators import action
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.response import Response
from .serializers import ArticleSerializer, AuthorSerializer, CommentSerializer
from .models import Article, Author, Comment
from .permissions import IsAuthorOrReadOnly


class ArticlesAPIViewSet(mixins.CreateModelMixin,
                    mixins.RetrieveModelMixin,
                    mixins.UpdateModelMixin,
                    mixins.DestroyModelMixin,
                    mixins.ListModelMixin,
                    viewsets.GenericViewSet):
    serializer_class = ArticleSerializer
    authentication_classes = [JWTAuthentication, ]
    permission_classes = [permissions.IsAuthenticated, ]

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'comments']:
            permission_classes = [permissions.AllowAny]

        elif self.action == 'create':
            permission_classes = [permissions.IsAuthenticated]

        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsAuthorOrReadOnly]

        else:
            permission_classes = [permissions.IsAuthenticated]

        return [permission() for permission in permission_classes]

    def get_queryset(self):
        pk = self.kwargs.get('pk')

        if not pk:
            return Article.objects.all()

        return Article.objects.filter(pk=pk)

    @action(detail=True, methods=['get'])
    def author(self, request, pk=None):
        try:
            article = self.get_object()
            author_name = article.author.user.get_full_name() or article.author.user.username
            return Response({'author_name': author_name})
        except Article.DoesNotExist:
            return Response(
                {'error': 'Статья не найдена'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(methods=['get'], detail=True)
    def comments(self, request, pk=None):
        try:
            article = self.get_object()
            comments = Comment.objects.select_related('author__user').filter(article=article)
            serializer = CommentSerializer(comments, many=True)
            return Response(serializer.data)
        except Article.DoesNotExist:
            return Response(
                {'error': 'Статья не найдена'},
                status=status.HTTP_404_NOT_FOUND
            )


class AuthorsAPIViewSet(mixins.CreateModelMixin,
                    mixins.RetrieveModelMixin,
                    mixins.UpdateModelMixin,
                    mixins.DestroyModelMixin,
                    mixins.ListModelMixin,
                    viewsets.GenericViewSet):
    serializer_class = AuthorSerializer
    permission_classes = (permissions.IsAuthenticated, )

    def get_permissions(self):
        if self.action in ['list']:
            permission_classes = [permissions.AllowAny]

        elif self.action == 'retrieve':
            permission_classes = [permissions.IsAuthenticated]

        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsAuthorOrReadOnly]

        else:
            permission_classes = [permissions.IsAuthenticated]

        return [permission() for permission in permission_classes]

    def get_queryset(self):
        pk = self.kwargs.get('pk')

        if not pk:
            return Author.objects.all()

        return Author.objects.filter(pk=pk)

    @action(detail=True, methods=['get'])
    def articles(self, request, pk=None):
        try:
            author = self.get_object()
            articles = Article.objects.filter(author=author)
            serializer = ArticleSerializer(articles, many=True)
            return Response(serializer.data)
        except Article.DoesNotExist:
            return Response(
                {'error': 'Статьи не найдены'},
                status=status.HTTP_404_NOT_FOUND
            )


class RegisterAPIView(generics.CreateAPIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny, ]
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email', '')

        if not username or not password:
            return Response({'error': 'username и password обязательны для заполнения'}, status=400)

        if User.objects.filter(username=username).exists():
            return Response({'error': 'Пользователь уже существует'}, status=400)

        user = User.objects.create_user(username=username, password=password, email=email)

        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
