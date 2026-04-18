<template>
  <div class="fixed inset-0 z-[150] flex flex-col bg-[#020617] text-white animate-in fade-in duration-500 overflow-hidden" :dir="dir">
    <!-- Studio Header -->
    <header class="h-24 border-b border-slate-800/50 flex items-center justify-between px-12 shrink-0 bg-slate-900/40 backdrop-blur-3xl relative">
      <div class="absolute inset-0 bg-gradient-to-r from-blue-500/10 via-transparent to-transparent pointer-events-none"></div>
      
      <div class="flex items-center gap-8 relative z-10">
        <div class="w-14 h-14 rounded-[1.25rem] bg-blue-500/10 flex items-center justify-center text-blue-500 border border-blue-500/20 shadow-lg shadow-blue-500/5">
           <svg xmlns="http://www.w3.org/2000/svg" class="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"></path><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path></svg>
        </div>
        <div>
          <h2 class="text-2xl font-black tracking-tight">استوديو القوالب — {{ bank.name }}</h2>
          <div class="flex items-center gap-2 mt-1">
             <div class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></div>
             <p class="text-[10px] text-slate-500 font-black uppercase tracking-[0.2em]">Cheque Calibration Engine v2.0</p>
          </div>
        </div>
      </div>

      <div class="flex items-center gap-6 relative z-10">
        <div class="flex bg-slate-950 border border-slate-800 p-1.5 rounded-2xl shadow-inner">
          <button @click="mode = 'design'" :class="['px-8 py-2.5 rounded-xl text-xs font-black transition-all duration-300', mode === 'design' ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/20' : 'text-slate-500 hover:text-white']">التصميم</button>
          <button @click="mode = 'preview'" :class="['px-8 py-2.5 rounded-xl text-xs font-black transition-all duration-300', mode === 'preview' ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/20' : 'text-slate-500 hover:text-white']">المعاينة</button>
        </div>
        
        <div class="w-px h-10 bg-slate-800 mx-2"></div>
        
        <BaseButton @click="saveTemplates" :disabled="saving" class="!px-10 !py-4 !rounded-2xl shadow-2xl shadow-blue-500/20">
          <span v-if="saving" class="w-4 h-4 border-3 border-white/20 border-t-white rounded-full animate-spin mr-2"></span>
          حفظ التغييرات
        </BaseButton>
        
        <button @click="$emit('close')" class="w-14 h-14 flex items-center justify-center rounded-2xl bg-slate-800/10 border border-slate-800 text-slate-500 hover:bg-rose-500 hover:text-white transition-all duration-500 group">
          <svg xmlns="http://www.w3.org/2000/svg" class="w-7 h-7 group-hover:rotate-90 transition-transform" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
        </button>
      </div>
    </header>

    <div class="flex-1 flex overflow-hidden">
      <!-- Left Controls Panel (Matching Image 3) -->
      <aside class="w-[420px] border-l border-slate-800/50 p-10 space-y-10 bg-[#0f172a]/30 backdrop-blur-xl shrink-0 overflow-y-auto custom-scrollbar relative z-20">
        
        <!-- Templates List Section -->
        <div class="space-y-6">
          <div class="flex items-center justify-between px-2">
             <label class="text-[10px] font-black text-slate-500 uppercase tracking-widest">اختيار القالب</label>
             <div class="flex gap-4">
                <button @click="resetToDefault" class="text-rose-500 hover:text-rose-400 font-bold text-[10px] uppercase tracking-widest">إعادة تعيين</button>
                <button @click="addNewTemplate" class="text-blue-500 hover:text-blue-400 font-bold text-[10px] uppercase tracking-widest">+ قالب جديد</button>
             </div>
          </div>
          
          <div class="grid grid-cols-1 gap-3">
             <div v-for="(t, idx) in templates" :key="idx" @click="activeIdx = idx" :class="['p-5 rounded-3xl border transition-all cursor-pointer flex justify-between items-center group/item', activeIdx === idx ? 'bg-blue-600 border-blue-400 text-white shadow-xl shadow-blue-600/20' : 'bg-slate-900/50 border-slate-800 hover:border-slate-700 text-slate-400']">
                <div class="flex items-center gap-4">
                   <div :class="['w-10 h-10 rounded-xl flex items-center justify-center font-black text-xs', activeIdx === idx ? 'bg-white/20' : 'bg-slate-800']">{{ idx + 1 }}</div>
                   <span class="text-sm font-black">{{ t.name }}</span>
                </div>
                <button v-if="templates.length > 1" @click.stop="removeTemplate(idx)" class="w-8 h-8 flex items-center justify-center rounded-lg hover:bg-rose-500/20 hover:text-rose-500 transition-all opacity-0 group-hover/item:opacity-100">
                   <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                </button>
             </div>
          </div>
        </div>

        <!-- Field Settings (Matching Controls in Image 3) -->
        <div v-if="activeTemplate" class="space-y-8 pt-8 border-t border-slate-800/50">
          <div class="flex items-center justify-between px-2">
             <label class="text-[10px] font-black text-slate-500 uppercase tracking-widest">إحداثيات الحقول</label>
             <div class="flex gap-2">
                 <div class="w-2 h-2 rounded-full bg-blue-500 animate-pulse"></div>
                 <span class="text-[9px] font-bold text-slate-600">Active Field Settings</span>
             </div>
          </div>

          <div class="grid grid-cols-1 gap-6">
            <div v-for="(field, key) in activeTemplate.fields" :key="key" @click="selectedField = key" :class="['p-6 rounded-[2rem] border transition-all cursor-pointer space-y-5', selectedField === key ? 'bg-slate-900 border-blue-500/50 ring-1 ring-blue-500/20 shadow-2xl shadow-blue-500/5' : 'bg-slate-900/40 border-slate-800 hover:border-slate-700']">
              
               <!-- Field Header -->
               <div class="flex items-center justify-between">
                 <div class="flex items-center gap-3">
                   <div :class="['w-8 h-8 rounded-xl flex items-center justify-center', selectedField === key ? 'bg-blue-500 text-white' : 'bg-slate-800 text-slate-400']">
                      <svg v-html="fieldIcons[key] || fieldIcons.payee" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"></svg>
                   </div>
                   <span class="text-sm font-black text-white whitespace-nowrap">{{ fieldLabels[key] || 'حقل غير معرف' }}</span>
                 </div>
                 <div class="flex items-center gap-3">
                   <span class="text-[8px] font-bold text-slate-600 uppercase">{{ field.enabled ? 'Active' : 'Hidden' }}</span>
                   <input type="checkbox" v-model="field.enabled" class="w-5 h-5 accent-blue-500 cursor-pointer rounded-lg border-slate-700 bg-slate-950">
                 </div>
               </div>

               <!-- Precision Controls (Using UI System) -->
               <div v-if="field.enabled" class="grid grid-cols-2 gap-x-4 gap-y-2 animate-in fade-in duration-300">
                  <BaseInput v-model.number="field.top" type="number" size="sm" label="Top (Y)" class="text-center" />
                  <BaseInput v-model.number="field.left" type="number" size="sm" label="Left (X)" class="text-center" />
                  <BaseInput v-model.number="field.width" type="number" size="sm" label="Width (W)" class="text-center" />
                  <BaseInput v-model.number="field.fontSize" type="number" size="sm" label="Size" class="text-center" />
               </div>
            </div>
          </div>
        </div>

        <!-- Background Image Management -->
        <div class="pt-8 border-t border-slate-800/50 space-y-6">
           <label class="text-[10px] font-black text-slate-500 uppercase tracking-widest px-2">صورة خلفية القالب</label>
           <div class="relative group cursor-pointer overflow-hidden rounded-[2.5rem] border-2 border-dashed border-slate-800 aspect-[2/1] flex flex-col items-center justify-center transition-all hover:bg-slate-900 hover:border-blue-500/50 group">
              <img v-if="activeTemplate?.image" :src="activeTemplate.image" class="absolute inset-0 w-full h-full object-cover opacity-30 group-hover:opacity-10 transition-opacity">
              <div class="relative z-10 text-center p-8 pointer-events-none">
                 <div class="w-14 h-14 bg-slate-800 rounded-2xl flex items-center justify-center mx-auto mb-4 group-hover:scale-110 transition-transform shadow-inner">
                    <svg xmlns="http://www.w3.org/2000/svg" class="w-7 h-7 text-slate-500 group-hover:text-blue-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>
                 </div>
                 <p class="text-[11px] font-black text-slate-400 uppercase tracking-widest">تغيير صورة الشيك</p>
                 <p class="text-[9px] text-slate-600 font-bold mt-2">Recommended: 1200 x 540 px</p>
              </div>
              <input type="file" @change="handleImageUpload" class="absolute inset-0 opacity-0 cursor-pointer">
           </div>
        </div>
      </aside>

      <!-- Stage / Canvas Area -->
      <main class="flex-1 bg-[#020617] p-20 flex items-center justify-center overflow-auto relative custom-scrollbar">
         <!-- Geometric Background Elements -->
         <div class="absolute inset-0 pattern-bg opacity-30"></div>
         <div class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] bg-blue-600/5 rounded-full blur-[150px] pointer-events-none"></div>

         <div class="relative scale-125">
            <!-- Canvas Container -->
            <div 
               ref="stage"
               class="relative bg-white shadow-[0_50px_100px_rgba(0,0,0,0.8)] overflow-hidden transition-all duration-700 transform" 
               :style="{ 
                 width: stageSize.width + 'mm', 
                 height: stageSize.height + 'mm',
                 backgroundImage: mode === 'design' ? `url(${activeTemplate?.image})` : 'none',
                 backgroundSize: '100% 100%',
                 borderRadius: '2px'
               }"
               :dir="dir"
            >
               <!-- Grid Helper for Design Mode -->
               <div v-if="mode === 'design'" class="absolute inset-0 opacity-[0.03] pointer-events-none" style="background-image: linear-gradient(#000 1px, transparent 1px), linear-gradient(90deg, #000 1px, transparent 1px); background-size: 10px 10px;"></div>

               <!-- Interactive Overlay Fields -->
               <div 
                 v-for="(field, key) in activeTemplate?.fields" 
                 :key="key"
                 v-show="field.enabled"
                 class="absolute select-none cursor-move flex items-center justify-center text-center font-bold transition-all p-1"
                 :class="[
                   mode === 'design' ? 'border-2 border-blue-600 bg-blue-500/20 text-blue-900 border-dashed hover:bg-blue-500/30' : 'border-transparent text-black',
                   selectedField === key ? 'border-solid bg-blue-600/30 shadow-[0_0_20px_rgba(37,99,235,0.3)] ring-2 ring-blue-400' : ''
                 ]"
                 :style="{ 
                   top: field.top + 'px', 
                   left: field.left + 'px', 
                   width: field.width + 'px', 
                   height: field.height + 'px',
                   fontSize: (field.fontSize / 1.1) + 'px',
                   lineHeight: '1.2'
                 }"
                 @mousedown="startDrag($event, key)"
               >
                  <!-- Labels / Values -->
                  <div class="truncate w-full h-full flex items-center justify-center leading-none">
                     {{ mode === 'design' ? (fieldLabels[key] || key) : getPreviewValue(key) }}
                  </div>
                  
                  <!-- Calibration UI Elements (Design Mode) -->
                  <template v-if="mode === 'design' && selectedField === key">
                     <div class="absolute -top-1.5 -left-1.5 w-3 h-3 bg-blue-600 border border-white rounded-full z-20"></div>
                     <div class="absolute -top-1.5 -right-1.5 w-3 h-3 bg-blue-600 border border-white rounded-full z-20"></div>
                     <div class="absolute -bottom-1.5 -left-1.5 w-3 h-3 bg-blue-600 border border-white rounded-full z-20"></div>
                     <div class="absolute -bottom-1.5 -right-1.5 w-3 h-3 bg-blue-600 border border-white rounded-full z-20"></div>
                  </template>
               </div>
            </div>

            <!-- Stage Metadata Decorations -->
            <div class="absolute -top-8 left-0 right-0 flex justify-between text-[8px] font-black text-slate-600 uppercase tracking-widest px-1">
               <span>Stage Resolution: 1:1 Actual Print</span>
               <span>Units: Real Millimeters (mm)</span>
            </div>
         </div>

         <!-- Interactive Zoom & Help Float -->
         <div class="fixed bottom-12 right-[460px] flex items-center gap-4 animate-in fade-in slide-in-from-bottom-4 duration-1000">
            <div class="bg-slate-900 border border-slate-800 rounded-2xl p-2 flex items-center shadow-2xl">
               <button @click="zoomOut" class="w-10 h-10 flex items-center justify-center text-slate-500 hover:text-white hover:bg-slate-800 rounded-xl transition-all">
                  <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><line x1="5" y1="12" x2="19" y2="12"></line></svg>
               </button>
               <div class="px-6 text-xs font-black text-white min-w-[80px] text-center tracking-widest">{{ Math.round(zoom * 100) }}%</div>
               <button @click="zoomIn" class="w-10 h-10 flex items-center justify-center text-slate-500 hover:text-white hover:bg-slate-800 rounded-xl transition-all">
                  <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
               </button>
            </div>
         </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import api from '@/core/api/client'
import { useLocaleDir } from '@/composables/useLocaleDir'

const { dir } = useLocaleDir()

const props = defineProps({
  bank: Object
})

const emit = defineEmits(['close', 'refresh'])

const mode = ref('design')
const saving = ref(false)
const zoom = ref(1.0)
const stage = ref(null)

const fieldLabels = {
  date: 'تاريخ الشيك',
  payee: 'المستفيد (ادفعوا لأمر)',
  amount_words: 'المبلغ كتابةً',
  amount_figures: 'المبلغ رقمياً'
}

const fieldIcons = {
  date: '<path d="M19 4H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2z"></path><polyline points="16 2 16 6"></polyline><polyline points="8 2 8 6"></polyline><line x1="3" y1="10" x2="21" y2="10"></line>',
  payee: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle>',
  amount_words: '<line x1="17" y1="10" x2="3" y2="10"></line><line x1="21" y1="6" x2="3" y2="6"></line><line x1="21" y1="14" x2="3" y2="14"></line><line x1="17" y1="18" x2="3" y2="18"></line>',
  amount_figures: '<line x1="12" y1="1" x2="12" y2="23"></line><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>'
}

const defaultFields = () => ({
  date: { top: 50, left: 150, width: 180, height: 35, fontSize: 16, enabled: true },
  payee: { top: 110, left: 100, width: 500, height: 35, fontSize: 18, enabled: true },
  amount_words: { top: 170, left: 100, width: 500, height: 50, fontSize: 14, enabled: true },
  amount_figures: { top: 195, left: 660, width: 120, height: 40, fontSize: 22, enabled: true }
})

const parseTemplates = (data) => {
  if (!data) return []
  if (Array.isArray(data)) return data
  try {
    const parsed = JSON.parse(data)
    return Array.isArray(parsed) ? parsed : []
  } catch (e) {
    console.error('Failed to parse templates:', e)
    return []
  }
}

const templates = ref([])

onMounted(() => {
  const initialTemplates = parseTemplates(props.bank?.templates)
  if (initialTemplates.length > 0) {
    templates.value = initialTemplates
  } else {
    templates.value = [
      { name: 'النموذج القياسي (Standard)', image: null, fields: defaultFields() }
    ]
  }
})

const activeIdx = ref(0)
const selectedField = ref('payee')
const stageSize = ref({ width: 210, height: 95 }) 

const activeTemplate = computed(() => templates.value[activeIdx.value] || null)

// Drag & Precision Adjustment Logic
let dragging = false
let startX, startY, origTop, origLeft

const startDrag = (e, key) => {
  if (mode.value === 'preview') return
  selectedField.value = key
  dragging = true
  
  // Guard for missing fields
  if (!activeTemplate.value.fields[key]) {
     activeTemplate.value.fields[key] = { ...defaultFields()[key] }
  }

  const field = activeTemplate.value.fields[key]
  startX = e.clientX
  startY = e.clientY
  origTop = field.top
  origLeft = field.left

  const onMouseMove = (ev) => {
    if (!dragging) return
    const dx = ev.clientX - startX
    const dy = ev.clientY - startY
    
    // Fixed: dx is added to origLeft to match mouse movement direction
    field.top = Math.max(0, Math.round(origTop + dy))
    field.left = Math.max(0, Math.round(origLeft + dx)) 
  }

  const onMouseUp = () => {
    dragging = false
    document.removeEventListener('mousemove', onMouseMove)
    document.removeEventListener('mouseup', onMouseUp)
  }

  document.addEventListener('mousemove', onMouseMove)
  document.addEventListener('mouseup', onMouseUp)
}

const handleImageUpload = (e) => {
  const file = e.target.files[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = (ev) => {
    activeTemplate.value.image = ev.target.result
  }
  reader.readAsDataURL(file)
}

const resetToDefault = () => {
  if (confirm('هل أنت متأكد من إعادة تعيين كافة الإحداثيات للوضع الافتراضي؟ قد تفقد التعديلات التي أجريتها.')) {
    activeTemplate.value.fields = defaultFields()
  }
}

const addNewTemplate = () => {
  templates.value.push({
    name: `قالب مخصص ${templates.value.length + 1}`,
    image: null,
    fields: defaultFields()
  })
  activeIdx.value = templates.value.length - 1
}

const removeTemplate = (idx) => {
  if (confirm('سيتم حذف إعدادات هذا القالب نهائياً، هل أنت متأكد؟')) {
    templates.value.splice(idx, 1)
    if (activeIdx.value >= templates.value.length) activeIdx.value = 0
  }
}

const saveTemplates = async () => {
  saving.value = true
  try {
    await api.put(`/banks/${props.bank.id}`, {
      ...props.bank,
      templates: templates.value
    })
    emit('refresh')
    alert('تم حفظ إعدادات المعايرة بنجاح')
  } catch (err) {
    alert('حدث خطأ أثناء الاتصال بالخادم')
  } finally {
    saving.value = false
  }
}

const getPreviewValue = (key) => {
  const samples = {
    date: '12 / 10 / 2026',
    payee: 'شركة العالمية للتوريدات والخدمات اللوجستية',
    amount_words: 'فقط وقدره سبعة وموعون ألفاً وخمسمائة جنيه مصري لا غير',
    amount_figures: '77,500.00'
  }
  return samples[key] || ''
}

const zoomIn = () => { if(zoom.value < 2) zoom.value += 0.1 }
const zoomOut = () => { if(zoom.value > 0.5) zoom.value -= 0.1 }

</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #1e293b;
  border-radius: 10px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: #334155;
}

.pattern-bg {
  background-image: radial-gradient(rgba(37, 99, 235, 0.1) 1px, transparent 1px);
  background-size: 30px 30px;
}

.shadow-inner { box-shadow: inset 0 2px 4px 0 rgba(0, 0, 0, 0.5); }

/* Hide number input arrows */
input::-webkit-outer-spin-button,
input::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}
</style>
