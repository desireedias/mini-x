from django.db import connection
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Post
from .permissions import IsAuthorOrReadOnly
from .serializers import PostSerializer


class PostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = Post.objects.filter(parent__isnull=True).select_related("author")

        user = self.request.user

        if user.is_authenticated:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT to_user_id
                    FROM users_user_following
                    WHERE from_user_id = %s
                    """,
                    [str(user.id)],
                )
                following_ids = [row[0] for row in cursor.fetchall()]

            following_ids.append(str(user.id))

            return queryset.filter(author_id__in=following_ids)

        return queryset

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)

        replies = instance.replies.all().select_related("author")
        replies_serializer = self.get_serializer(
            replies, many=True, context={"request": request}
        )

        data = serializer.data
        data["replies"] = replies_serializer.data
        return Response(data)


class PostLikeToggleView(APIView):
    permission_classes = [permissions.IsAuthenticatedO]

    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        user = request.user

        if post.likes.filter(id=user.id).exists():
            post.likes.remove(user)
            liked = False
        else:
            post.likes.add(user)
            liked = True
        return Response(
            {"is_liked": liked, "likes_count": post.likes.count()},
            status=status.HTTP_200_OK,
        )
