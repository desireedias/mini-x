import { cookies } from "next/headers";
import { unstable_rethrow } from "next/navigation";

import { API_URL } from "@/lib/api";

import { FeedList } from "./_components/feed-list";
import { PostBox } from "./_components/post-box";

async function getPosts() {
  try {
    const cookieStore = await cookies();

    const rawToken =
      cookieStore.get("better-auth.session_token")?.value ||
      cookieStore.get("__Secure-better-auth.session_token")?.value ||
      cookieStore.get("session_token")?.value;

    const cleanToken = rawToken ? rawToken.split(".")[0] : null;

    const headers: Record<string, string> = {};

    if (cleanToken) {
      headers["Authorization"] = `Bearer ${cleanToken}`;
    }

    const res = await fetch(`${API_URL}/api/posts/`, {
      headers,
      cache: "no-store",
    });

    if (!res.ok) return [];
    return res.json();
  } catch (error) {
    unstable_rethrow(error);
    console.error("Erro ao carregar posts no Server Component:", error);
    return [];
  }
}

export default async function FeedPage() {
  const posts = await getPosts();

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-bold">Home Page</h1>
      <PostBox />
      <FeedList posts={posts} />
    </div>
  );
}
