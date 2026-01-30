<template>
  <div class="delivery-checker">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>配送范围查询</span>
          <el-tag type="info" size="small">高德地图</el-tag>
        </div>
      </template>

      <div class="delivery-form">
        <el-form :model="form" label-width="100px">
          <el-form-item label="配送地址">
            <el-input
              v-model="form.address"
              placeholder="请输入您的地址，例如：北京市海淀区中关村大街1号"
              size="large"
            />
          </el-form-item>

          <el-form-item label="出行方式">
            <el-select v-model="form.travelMode" placeholder="选择出行方式" size="large">
              <el-option label="步行" :value="1" />
              <el-option label="骑行（电动车）" :value="2" />
              <el-option label="驾车" :value="3" />
            </el-select>
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              size="large"
              @click="checkDelivery"
              :loading="loading"
            >
              查询配送范围
            </el-button>
          </el-form-item>
        </el-form>
      </div>

      <div v-if="result" class="delivery-result">
        <el-alert
          :title="result.message"
          :type="result.in_range ? 'success' : 'warning'"
          :closable="false"
          show-icon
        />

        <div v-if="result.distance" class="result-details">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="地址">
              {{ result.formatted_address }}
            </el-descriptions-item>
            <el-descriptions-item label="距离">
              <span style="color: #F56C6C; font-weight: bold;">
                {{ result.distance.toFixed(2) }} 公里
              </span>
            </el-descriptions-item>
            <el-descriptions-item label="预计时间">
              <span style="color: #F56C6C; font-weight: bold;">
                {{ Math.floor(result.duration / 60) }} 分钟
                {{ result.duration % 60 }} 秒
              </span>
            </el-descriptions-item>
            <el-descriptions-item label="配送状态">
              <el-tag :type="result.in_range ? 'success' : 'danger'">
                {{ result.in_range ? '可配送' : '超出范围' }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref } from 'vue'
import { deliveryAPI } from '../api/index.js'

export default {
  name: 'DeliveryChecker',
  setup() {
    const form = ref({
      address: '',
      travelMode: 2
    })
    const loading = ref(false)
    const result = ref(null)

    const checkDelivery = async () => {
      if (!form.value.address.trim()) {
        return
      }

      loading.value = true
      try {
        const response = await deliveryAPI.checkRange(
          form.value.address,
          form.value.travelMode
        )
        result.value = response
      } catch (error) {
        result.value = {
          success: false,
          in_range: false,
          message: '查询失败，请稍后再试',
          distance: 0,
          duration: 0,
          formatted_address: form.value.address
        }
      } finally {
        loading.value = false
      }
    }

    return {
      form,
      loading,
      result,
      checkDelivery
    }
  }
}
</script>

<style scoped>
.delivery-checker {
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.delivery-form {
  margin-bottom: 20px;
}

.delivery-result {
  margin-top: 20px;
}

.result-details {
  margin-top: 20px;
}
</style>
