<template>
  <div class="min-h-screen bg-slate-50">
    <AppNav />
    <main>
      <router-view />
    </main>
  </div>
</template>

<script setup>
import AppNav from './components/AppNav.vue'
</script>