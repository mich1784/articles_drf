from rest_framework import serializers
from .models import Article, Author, Comment


class AuthorSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Author
        fields = ['id', 'full_name', 'bio']

    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username

class ArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = ['id', 'title', 'content', 'author', 'created_at', 'updated_at', 'published']

class CommentSerializer(serializers.ModelSerializer):
    article_id = serializers.IntegerField(source='article.id', read_only=True)
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'article_id', 'author_name', 'content', 'created_at']

    def get_author_name(self, obj):
        return obj.author.user.get_full_name() or obj.author.user.username
