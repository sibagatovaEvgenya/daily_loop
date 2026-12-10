<template>
  <article class="news-card">
    <span class="news-tag">{{ news.topic?.name || 'Новость' }}</span>
    <h3 class="news-title">{{ news.title }}</h3>
    <img
      v-if="news.image_url"
      :src="news.image_url"
      alt=""
      style="width: 100%; border-radius: 14px; margin-bottom: 12px"
    />
    <p class="news-text">{{ news.content }}</p>
    <div class="news-meta">
      <button
        class="filter-btn"
        :class="{ active: news.my_reaction === 1 }"
        @click="$emit('react', { id: news.id, reaction: 1 })"
      >👍 {{ news.likes_count }}</button>
      <button
        class="filter-btn"
        :class="{ active: news.my_reaction === -1 }"
        @click="$emit('react', { id: news.id, reaction: -1 })"
      >👎 {{ news.dislikes_count }}</button>
    </div>
  </article>
</template>

<script setup>
defineProps({ news: { type: Object, required: true } })
defineEmits(['react'])
</script>
