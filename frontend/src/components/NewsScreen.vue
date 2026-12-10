<template>
    <section class="screen">
        <div class="news-filters">
            <button
            class="filter-btn"
            :class="{ active: filter === 'all' }"
            @click="filter = 'all'; load()"
            >Все</button>
            <button
            v-for="t in topics"
            :key="t.slug"
            class="filter-btn"
            :class="{ active: filter === t.slug }"
            @click="filter = t.slug; load()"
            >{{ t.name }}</button>

        </div>
        <div class="news-filters news-grid">
            <NewCard
            v-for="n in news"
            :key="n.id"
            :news="n"
            @react="onReact"
            />
        </div>
    </section>
</template>

<script setup>
import {onMounted, ref } from 'vue'
import { api } from '../js/api.js'
import NewCard from './NewCard.vue'

const news = ref([])
const topics = ref([])
const filter = ref('all')

async function load() {
    news.value = await api.news(filter.value === 'all' ? null : filter.value)
}

async function onReact({ id, reaction }) {
    const res = await api.react(id, reaction)
    const item = news.value.find((n) => n.id === id)
    if (item) {
        item.likes_count = res.likes_count
        item.dislikes_count = res.dislikes_count
        item.my_reaction = res.my_reaction
    }
}

onMounted(async () => {
    topics.value = await api.topics()
    await load()
})

</script>