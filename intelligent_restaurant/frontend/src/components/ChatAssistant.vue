<template>
  <div class="chat-assistant">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>智能对话助手</span>
          <el-tag type="success" size="small">RAG + 智能体</el-tag>
        </div>
      </template>

      <div class="chat-history" ref="chatHistoryRef">
        <div
          v-for="(message, index) in messages"
          :key="index"
          :class="['message', message.role]"
        >
          <div class="message-content">
            <div class="message-role">{{ message.role === 'user' ? '用户' : '助手' }}</div>
            <div class="message-text" v-html="formatMessage(message.content)"></div>
            <div v-if="message.menu_ids && message.menu_ids.length > 0" class="message-actions">
              <el-button type="primary" size="small" @click="scrollToMenu(message.menu_ids)">
                查看推荐菜品
              </el-button>
            </div>
          </div>
        </div>
      </div>

      <div class="chat-input">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          placeholder="请输入您的问题，例如：推荐一道菜、营业时间是什么、能不能送到某个地址..."
          @keydown.ctrl.enter="sendMessage"
        />
        <div class="input-actions">
          <el-button type="primary" @click="sendMessage" :loading="loading">
            发送 (Ctrl+Enter)
          </el-button>
          <el-button @click="clearHistory">清空对话</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, nextTick } from 'vue'
import { chatAPI } from '../api/index.js'

export default {
  name: 'ChatAssistant',
  emits: ['highlight-menu'],
  setup(props, { emit }) {
    const messages = ref([])
    const inputMessage = ref('')
    const loading = ref(false)
    const chatHistoryRef = ref(null)

    const formatMessage = (content) => {
      if (!content) return ''
      return content
        .replace(/^#{1,6} (.*?)$/gm, (match, p1) => {
          const level = match.trim().split(' ')[0].length
          return `<h${level}>${p1}</h${level}>`
        })
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/^- (.*?)$/gm, '<li>$1</li>')
        .replace(/\n/g, '<br/>')
    }

    const scrollToBottom = async () => {
      await nextTick()
      if (chatHistoryRef.value) {
        chatHistoryRef.value.scrollTop = chatHistoryRef.value.scrollHeight
      }
    }

    const sendMessage = async () => {
      if (!inputMessage.value.trim() || loading.value) return

      const userMessage = inputMessage.value.trim()
      messages.value.push({
        role: 'user',
        content: userMessage
      })

      inputMessage.value = ''
      loading.value = true

      await scrollToBottom()

      try {
        const response = await chatAPI.sendMessage(userMessage)

        const assistantMessage = {
          role: 'assistant',
          content: response.response || response.recommendation || '抱歉，我无法理解您的问题。',
          type: response.type,
          menu_ids: response.menu_ids || []
        }

        messages.value.push(assistantMessage)

        if (assistantMessage.menu_ids.length > 0) {
          emit('highlight-menu', assistantMessage.menu_ids)
        }
      } catch (error) {
        messages.value.push({
          role: 'assistant',
          content: '抱歉，服务暂时不可用，请稍后再试。'
        })
      } finally {
        loading.value = false
        await scrollToBottom()
      }
    }

    const clearHistory = () => {
      messages.value = []
    }

    const scrollToMenu = (menuIds) => {
      emit('highlight-menu', menuIds)
    }

    return {
      messages,
      inputMessage,
      loading,
      chatHistoryRef,
      formatMessage,
      sendMessage,
      clearHistory,
      scrollToMenu
    }
  }
}
</script>

<style scoped>
.chat-assistant {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chat-history {
  height: 400px;
  overflow-y: auto;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 20px;
}

.message {
  margin-bottom: 20px;
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message.assistant {
  justify-content: flex-start;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 8px;
  background-color: white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.message.user .message-content {
  background-color: #409EFF;
  color: white;
}

.message-role {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.message.user .message-role {
  color: rgba(255, 255, 255, 0.8);
}

.message-text {
  line-height: 1.6;
}

.message-actions {
  margin-top: 10px;
}

.chat-input {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.input-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}
</style>
