<template>
  <div id="app">
    <el-container class="main-container">
      <el-header class="header">
        <div class="header-content">
          <h1>智能餐厅管理系统</h1>
          <div class="header-tags">
            <el-tag type="success" size="small">RAG</el-tag>
            <el-tag type="primary" size="small">智能体</el-tag>
            <el-tag type="warning" size="small">向量检索</el-tag>
          </div>
        </div>
      </el-header>

      <el-main class="main-content">
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="panel">
              <ChatAssistant @highlight-menu="handleHighlightMenu" />
            </div>
          </el-col>

          <el-col :span="8">
            <div class="panel">
              <DeliveryChecker />
            </div>
          </el-col>

          <el-col :span="8">
            <div class="panel">
              <MenuDisplay :highlighted-items="highlightedItems" ref="menuDisplayRef" />
            </div>
          </el-col>
        </el-row>
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { ref } from 'vue'
import ChatAssistant from './components/ChatAssistant.vue'
import DeliveryChecker from './components/DeliveryChecker.vue'
import MenuDisplay from './components/MenuDisplay.vue'

export default {
  name: 'App',
  components: {
    ChatAssistant,
    DeliveryChecker,
    MenuDisplay
  },
  setup() {
    const highlightedItems = ref([])
    const menuDisplayRef = ref(null)

    const handleHighlightMenu = (menuIds) => {
      highlightedItems.value = menuIds.map(id => id.toString())

      setTimeout(() => {
        if (menuDisplayRef.value) {
          const menuElement = document.querySelector('.menu-display')
          if (menuElement) {
            menuElement.scrollIntoView({ behavior: 'smooth' })
          }
        }
      }, 300)
    }

    return {
      highlightedItems,
      menuDisplayRef,
      handleHighlightMenu
    }
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial,
    'Noto Sans', sans-serif, 'Apple Color Emoji', 'Segoe UI Emoji', 'Segoe UI Symbol',
    'Noto Color Emoji';
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  height: 100vh;
}

.main-container {
  height: 100vh;
}

.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.header-content h1 {
  margin: 0;
  font-size: 28px;
  font-weight: 600;
}

.header-tags {
  display: flex;
  gap: 8px;
}

.main-content {
  padding: 20px;
  background-color: #f5f7fa;
  overflow-y: auto;
}

.panel {
  height: 100%;
  display: flex;
  flex-direction: column;
}
</style>
