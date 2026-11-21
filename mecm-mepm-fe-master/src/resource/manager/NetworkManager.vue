<!--
  - Copyright 2021 Huawei Technologies Co., Ltd.
  -
  - Licensed under the Apache License, Version 2.0 (the "License");
  - you may not use this file except in compliance with the License.
  - You may obtain a copy of the License at
  -
  -     http://www.apache.org/licenses/LICENSE-2.0
  -
  - Unless required by applicable law or agreed to in writing, software
  - distributed under the License is distributed on an "AS IS" BASIS,
  - WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
  - See the License for the specific language governing permissions and
  - limitations under the License.
  -->
<template>
  <div class="network-content">
    <div class="search-createBtn">
      <el-row :gutter="24">
        <el-col
          :span="8"
          class="search-col"
        >
          <el-input
            v-model="nameQueryVal"
            @change="queryNetwork"
            :placeholder="$t('resourceMgr.searchPlaceholder')"
            class="enterinput lt"
            suffix-icon="el-icon-search"
          />
        </el-col>
        <el-col
          :span="12"
          class="create-col"
        >
          <el-button
            :class="language==='cn'? 'create-btn':'create-btn-en'"
            id="createNetworkBtn"
            @click="createNetwork()"
          >
            {{ $t('resourceMgr.createNetwork') }}
          </el-button>
        </el-col>
      </el-row>
    </div>
    <div class="network-table">
      <el-table
        :data="currentPageData"
        class="tableStyle"
        ref="multipleTable"
        v-loading="dataLoading"
        @sort-change="sortMethod"
        height="400"
      >
        <el-table-column
          prop="name"
          :label="$t('resourceMgr.name')"
          width="150"
          sortable="custom"
        />
        <el-table-column
          prop="subnetsAssociated"
          :label="$t('resourceMgr.subnetsAssociated')"
          width="180"
        >
          <template slot-scope="scope">
            <el-tooltip
              placement="top"
              width="180"
              effect="dark"
              :content="scope.row.subnetsAssociated"
              v-if="scope.row.subnetsAssociated.length>20"
            >
              <div>{{ scope.row.subnetsAssociated }}</div>
              <div slot="reference">
                {{ scope.row.subnetsAssociated }}
              </div>
            </el-tooltip>
            <div v-else>
              {{ scope.row.subnetsAssociated }}
            </div>
          </template>
        </el-table-column>
        <el-table-column
          prop="shared"
          :label="$t('resourceMgr.shared')"
          width="110"
          :formatter="formatBoolean"
        />
        <el-table-column
          prop="external"
          :label="$t('resourceMgr.external')"
          :formatter="formatBoolean"
          width="130"
        />
        <el-table-column
          prop="status"
          :label="$t('resourceMgr.status')"
          width="110"
        />
        <el-table-column
          prop="adminState"
          :label="$t('resourceMgr.adminStatus')"
          width="145"
          :formatter="formatBoolean"
        />
        <el-table-column
          prop="availability"
          :label="$t('resourceMgr.availability')"
          width="200"
        />
        <el-table-column
          :label="$t('resourceMgr.operator')"
          width="170"
          fixed="right"
        >
          <template slot-scope="scope">
            <el-button
              class="operations_btn"
              id="networkEditBtn"
              @click.native.prevent="editNetwork(scope.row)"
              type="text"
              size="small"
              :disabled="true"
            >
              {{ $t('resourceMgr.edit') }}
            </el-button>
            <el-button
              class="operations_btn"
              id="networkDeleteBtn"
              @click.native.prevent="deleteNetwork(scope.row)"
              type="text"
              size="small"
            >
              {{ $t('resourceMgr.delete') }}
            </el-button>
          </template>
        </el-table-column>
        <template slot="empty">
          <div>
            <img
              src="../../assets/images/empty.png"
              alt=""
              style="padding: 10px;"
            >
            <p>{{ $t('resourceMgr.noData') }}</p>
          </div>
        </template>
      </el-table>
      <div class="pageBar">
        <pagination
          :page-sizes="[10,15,20,25]"
          :table-data="paginationData"
          :counts="counts"
          @getCurrentPageData="getCurrentPageData"
        />
      </div>
    </div>
    <div v-if="isShowForm">
      <NetworkForm
        v-model="isShowForm"
        @reloadTableData="reloadTableData"
      />
    </div>
  </div>
</template>
<script>
import pagination from '../../components/Pagination.vue'
import NetworkForm from '../form/NetworkForm.vue'
import { resController } from '../../tools/request.js'
export default {
  components: {
    pagination,
    NetworkForm
  },
  props: {
  },
  data () {
    return {
      nameQueryVal: '',
      paginationData: [],
      counts: 0,
      currentPageData: [],
      isShowForm: false,
      dataLoading: true,
      language: localStorage.getItem('language')
    }
  },
  methods: {
    editNetwork () {
      // This is intentional
    },
    formatBoolean (row, column, cellValue) {
      var ret = ''
      if (cellValue) {
        ret = 'true'
      } else {
        ret = 'false'
      }
      return ret
    },
    deleteNetwork (row) {
      this.$confirm(this.$t('resourceMgr.deleteNetworkMessage'), this.$t('resourceMgr.deleteNetworkTitle'), {
        confirmButtonText: this.$t('common.confirm'),
        cancelButtonText: this.$t('common.cancel'),
        type: 'warning'
      }).then(() => {
        let _hostIp = sessionStorage.getItem('hostIp')
        resController.deleteNetworkByNetworkId(_hostIp, row.id).then(res => {
          this.$message.success(this.$t('resourceMgr.deleteSuccess'))
          this.paginationData.splice(this.paginationData.findIndex(item => item.id === row.id), 1)
        }).catch((error) => {
          console.log(error)
          this.$message.error(this.$t('resourceMgr.deleteNetworkFailed'))
        })
      }).catch(() => {
        // This is intentional
      })
    },
    createNetwork () {
      this.isShowForm = true
    },
    filterTableData (val, key) {
      this.dataLoading = true
      let _hostIp = sessionStorage.getItem('hostIp')
      resController.queryNetworksByMechost(_hostIp).then(res => {
        this.paginationData = this.transferData(res.data.data)
        this.paginationData = this.paginationData.filter(item => {
          let _itemVal = item[key].toLowerCase()
          return _itemVal.indexOf(val) > -1
        })
        if (this.paginationData.length === 0) {
          this.counts = 3
        }
        this.currentPageData = this.paginationData
        this.dataLoading = false
      }).catch(() => {
        this.dataLoading = false
        this.$message.error(this.$t('resourceMgr.queryNetworksFailed'))
      })
    },
    changeCounts () {
      this.counts = 0
    },
    queryNetwork () {
      if (this.nameQueryVal === '') {
        this.counts = 1
      } else {
        this.counts = 0
      }
      if (this.nameQueryVal && this.nameQueryVal.length > 0) {
        this.filterTableData(this.nameQueryVal, 'name')
      } else {
        this.reloadTableData()
      }
    },
    getCurrentPageData (data) {
      this.currentPageData = data
      if (this.currentPageData.length === 0) {
        this.currentPageData = this.paginationData
      }
    },
    transferData (dataList) {
      let _tempTableData = []
      dataList.forEach(item => {
        let _temp = {
          id: item.id,
          name: item.name,
          shared: item.shared,
          external: item.external,
          adminState: item.adminState,
          status: item.status,
          subnetsAssociated: this.getSubnetsAssociated(item.subnets),
          availability: item.availabilityZones[0]
        }
        _tempTableData.push(_temp)
      })
      return _tempTableData
    },
    getSubnetsAssociated (dataList) {
      let _results = ''
      dataList.forEach(item => {
        let _item = item.name + ' ' + item.cidr + '\n\r'
        _results += _item
      })
      return _results
    },
    getTableData () {
      let _hostIp = sessionStorage.getItem('hostIp')
      resController.queryNetworksByMechost(_hostIp).then(res => {
        this.paginationData = this.transferData(res.data.data)
        this.currentPageData = this.paginationData
        this.dataLoading = false
      }).catch(() => {
        this.dataLoading = false
        this.$message.error(this.$t('resourceMgr.queryNetworksFailed'))
      })
    },
    reloadTableData () {
      this.getTableData()
    },
    sortMethod (column) {
      if (column.order === 'ascending') {
        this.paginationData.sort((a, b) => {
          if (a.name.toLowerCase() > b.name.toLowerCase()) {
            return 1
          }
          return -1
        })
      } else if (column.order === 'descending') {
        this.paginationData.sort((a, b) => {
          if (a.name.toLowerCase() > b.name.toLowerCase()) {
            return -1
          }
          return 1
        })
      }
    }
  },
  mounted () {
    this.getTableData()
    sessionStorage.setItem('isChild', 'father')
  },
  watch: {
    '$i18n.locale': function () {
      this.language = localStorage.getItem('language')
    }
  }
}
</script>
<style lang="less" scoped>
.network-content{
  width: 1053px;
  height: 613px;
  padding-top: 1px;
  border-radius: 16px;
  box-shadow: 0px 3px 62px 6px rgba(226, 220, 247, 0.6) inset;
  .search-createBtn{
    .search-col{
      margin-top: 30px;
      margin-left: 30px;
    }
    .create-col{
      text-align: center;
      .create-btn-en{
        margin-left: 440px;
      }
    }
  }
  .network-table{
    width: 1000px;
    margin: 30px auto;
    .tableStyle /deep/ .el-table__fixed-right-patch{
      background-color: #edeef8 !important;
    }
    .tableStyle /deep/ .el-table__body .el-table__row.hover-row td{
      background-color: rgba(46,20,124,0.7) !important;
    }
  }
}
</style>
