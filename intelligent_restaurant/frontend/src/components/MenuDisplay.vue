
<template>
  <div class="menu-display">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>菜品列表</span>
          <div class="header-actions">
            <el-button type="primary" size="small" @click="loadMenu" :loading="loading">
              刷新菜单
            </el-button>
            <el-button type="success" size="small" @click="syncVectors" :loading="syncing">
              同步向量
            </el-button>
          </div>
        </div>
      </template>

      <div v-if="menuItems.length > 0" class="menu-grid">
        <div
          v-for="item in menuItems"
          :key="item.id"
          class="menu-item"
          :class="{ 'highlighted': highlightedItems.includes(item.id.toString()) }"
        >
          <div class="menu-item-header">
            <h3>{{ item.dish_name }}</h3>
            <span class="price">{{ item.formatted_price }}</span>
          </div>

          <div class="menu-item-body">
            <p class="description">{{ item.description }}</p>

            <div class="tags">
              <el-tag size="small" type="info">{{ item.category }}</el-tag>
              <el-tag size="small" :type="getSpiceType(item.spice_level)">
                {{ item.spice_text }}
              </el-tag>
              <el-tag v-if="item.is_vegetarian" size="small" type="success">
                素食
              </el-tag>
              <el-tag
                v-if="highlightedItems.includes(item.id.toString())"
                size="small"
                type="danger"
              >
                推荐
              </el-tag>
            </div>

            <div v-if="item.flavor" class="flavor">
              <el-tag size="small" type="warning">{{ item.flavor }}</el-tag>
            </div>

            <div v-if="item.allergens" class="allergens">
              <el-text size="small" type="danger">过敏原: {{ item.allergens }}</el-text>
            </div>
          </div>
        </div>
      </div>

      <div v-else-if="!loading" class="empty-state">
        <el-empty description="暂无菜品数据" />
      </div>

      <div v-if="loading" class="loading-state">
        <el-skeleton :rows="5" animated />
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { menuAPI } from '../api/index.js'

export default {
  name: 'MenuDisplay',
  props: {
    highlightedItems: {
      type: Array,
      default: () => []
    }
  },
  setup(props) {
    const menuItems = ref([])
    const loading = ref(false)
    const syncing = ref(false)

    const getSpiceType = (level) => {
      const types = ['', 'success', 'warning', 'danger']
      return types[level] || ''
    }

    const loadMenu = async () => {
      loading.value = true
      try {
        const response = await menuAPI.getMenuList()
        menuItems.value = response.menu_items || []
      } catch (error) {
        console.error('加载菜单失败:', error)
        menuItems.value = []
      } finally {
        loading.value = false
      }
    }

    const syncVectors = async () => {
      syncing.value = true
      try {
        const response = await menuAPI.syncVectors()
        if (response.success) {
          alert(response.message)
        } else {
          alert('同步失败: ' + response.message)
        }
      } catch (error) {
        alert('同步失败: ' + error.message)
      } finally {
        syncing.value = false
      }
    }

    onMounted(() => {
      loadMenu()
    })

    return {
      menuItems,
      loading,
      syncing,
      getSpiceType,
      loadMenu,
      syncVectors
    }
  }
}
</script>

<style scoped>
.menu-display {
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.menu-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  max-height: 600px;
  overflow-y: auto;
}

.menu-item {
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 16px;
  transition: all 0.3s;
  background-color: white;
}

.menu-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.menu-item.highlighted {
  border: 2px solid #F56C6Cari;
  box-shadow: 0 0 15px rgba(245, 108, 108, 0.4);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    box-shadow: 0 0 15px rgba(245, 108, 108, 0.4);
  }
  50% {
    box-shadow: 0 0 25px rgba(245, 108, 108, 0.8);
  }
}

.menu-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
}

.menu-item-header h3 {
  margin: 0;
  font-size: 18px;
  color: #303133;
}

.price {
  color: #F56C6C;
  font-size: 20px;
  font-weight: bold;
}

.menu-item-body {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.description {
  margin: 0;
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

.tags {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.flavor {
  margin-top: 4px;
}

.allergens {
  margin-top: 4px;
}

.empty-state,
.loading-state {
  padding: 40px;
  text-align: center;
}
</style>
