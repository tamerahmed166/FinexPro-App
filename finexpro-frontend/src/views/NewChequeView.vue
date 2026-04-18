<template>
  <div
    class="min-h-screen bg-slate-100 dark:bg-[#020617] animate-in fade-in duration-700"
    :dir="dir"
  >
    <div class="max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-10 py-6 lg:py-10 space-y-6 lg:space-y-8">
      <!-- Top: title + verification + actions -->
      <header class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div class="flex flex-wrap items-center gap-4">
          <div class="flex items-center gap-3">
            <div
              class="w-11 h-11 rounded-xl bg-indigo-600 flex items-center justify-center text-white shadow-lg shadow-indigo-600/25 ring-2 ring-indigo-500/20"
            >
              <svg class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <path d="M12 5v14M5 12h14" />
              </svg>
            </div>
            <div>
              <h1 class="text-xl sm:text-2xl font-black text-page-title tracking-tight">إصدار يدوي</h1>
              <p class="text-xs font-bold text-page-sub mt-0.5">معاينة مباشرة وتفاصيل الشيك قبل الاعتماد</p>
            </div>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <span
              :class="[
                'inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[10px] font-black border transition-colors',
                kycVerified
                  ? 'bg-emerald-500/10 text-emerald-800 border-emerald-500/25 dark:text-emerald-400'
                  : 'bg-slate-200/80 text-slate-500 border-slate-300/60 dark:bg-slate-800 dark:text-slate-500 dark:border-white/10',
              ]"
            >
              <svg class="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                <polyline points="22 4 12 14.01 9 11.01" />
              </svg>
              تحقق المستفيد
            </span>
            <span
              :class="[
                'inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[10px] font-black border transition-colors',
                fundsVerified
                  ? 'bg-indigo-500/10 text-indigo-800 border-indigo-500/30 dark:text-indigo-300'
                  : 'bg-slate-200/80 text-slate-500 border-slate-300/60 dark:bg-slate-800 dark:text-slate-500 dark:border-white/10',
              ]"
            >
              <svg class="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <rect x="2" y="6" width="20" height="12" rx="2" />
                <path d="M6 10h.01M10 10h.01" />
              </svg>
              التحقق المالي
            </span>
          </div>
        </div>
        <div class="flex items-center gap-2">
          <button
            type="button"
            disabled
            class="px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-wider border border-slate-200 bg-white/80 text-slate-400 cursor-not-allowed dark:bg-slate-900/50 dark:border-white/10"
            title="قريباً"
          >
            الأرشيف
          </button>
          <button
            type="button"
            disabled
            class="px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-wider border border-slate-200 bg-white/80 text-slate-400 cursor-not-allowed dark:bg-slate-900/50 dark:border-white/10"
            title="قريباً"
          >
            رفع دفعة
          </button>
        </div>
      </header>

      <!-- Cheque books strip -->
      <div
        v-if="form.bank_id && filteredBooks.length"
        class="surface-panel rounded-2xl border border-slate-200/90 dark:border-white/10 p-4 shadow-sm"
      >
        <p class="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-3 px-1">دفتر الشيكات النشط</p>
        <div class="flex gap-3 overflow-x-auto pb-1 custom-scrollbar-x">
          <button
            v-for="book in filteredBooks"
            :key="book.id"
            type="button"
            @click="form.cheque_book_id = book.id"
            :class="[
              'shrink-0 min-w-[200px] rounded-xl border px-4 py-3 text-right transition-all text-start',
              form.cheque_book_id === book.id
                ? 'bg-indigo-600 border-indigo-600 text-white shadow-lg shadow-indigo-600/25'
                : 'bg-white border-slate-200 hover:border-indigo-300 dark:bg-slate-950/60 dark:border-white/10',
            ]"
          >
            <div class="flex items-center justify-between gap-2">
              <span
                :class="[
                  'text-[9px] font-black uppercase tracking-wider',
                  form.cheque_book_id === book.id ? 'text-indigo-100' : 'text-slate-500',
                ]"
              >
                {{ form.cheque_book_id === book.id ? 'نشط' : 'دفتر' }}
              </span>
              <span class="text-[10px] font-mono font-bold opacity-90">{{ book.book_name }}</span>
            </div>
            <p :class="['text-xs font-bold mt-1 truncate', form.cheque_book_id === book.id ? 'text-white' : 'text-page-title']">
              {{ book.current_number }} ← {{ book.end_number }}
            </p>
          </button>
        </div>
      </div>

      <!-- Main: معاينة يساراً، تفاصيل يميناً (شبكة LTR لتثبيت الموضع البصري) -->
      <div class="grid grid-cols-1 xl:grid-cols-12 gap-6 lg:gap-8 items-start" dir="ltr">
        <!-- Live preview (أوسع — يسار الشاشة) -->
        <section class="xl:col-span-9 space-y-4" :dir="dir">
          <div
            class="surface-panel rounded-[1.25rem] lg:rounded-2xl border border-slate-200/90 dark:border-white/10 overflow-hidden shadow-md"
          >
            <div
              class="flex flex-wrap items-center justify-between gap-3 px-4 py-3.5 border-b border-slate-200/80 dark:border-white/10 bg-white dark:bg-slate-900/60"
            >
              <div class="flex flex-wrap items-center gap-3 min-w-0 flex-1">
                <div class="min-w-0">
                  <div class="flex flex-wrap items-center gap-2">
                    <h2 class="text-base font-black text-slate-900 dark:text-white tracking-tight">معاينة الشيك المباشرة</h2>
                    <span
                      v-if="activeTemplateName"
                      class="inline-flex items-center px-2.5 py-1 rounded-full text-[10px] font-bold bg-slate-100 text-slate-700 border border-slate-200/90 dark:bg-slate-800/90 dark:text-slate-200 dark:border-white/10"
                    >
                      قالب: {{ activeTemplateName }}
                    </span>
                    <div v-if="selectedBankTemplates.length > 1" class="flex items-center gap-1.5">
                      <label class="sr-only">تبديل القالب</label>
                      <select
                        v-model.number="form.template_idx"
                        class="text-[10px] font-black rounded-lg border border-slate-200 bg-white px-2 py-1.5 dark:bg-slate-950 dark:border-white/10 dark:text-white outline-none focus:ring-2 focus:ring-indigo-500/40 max-w-[180px]"
                      >
                        <option v-for="(t, idx) in selectedBankTemplates" :key="idx" :value="idx">
                          {{ t.name || `قالب ${idx + 1}` }}
                        </option>
                      </select>
                    </div>
                  </div>
                  <p class="text-[10px] font-bold text-slate-500 dark:text-slate-400 mt-1">
                    {{ selectedBankName || 'اختر البنك لعرض القالب' }}
                  </p>
                </div>
              </div>
              <div
                class="flex items-center gap-1.5 rounded-xl p-1 bg-slate-100/90 dark:bg-slate-950/80 border border-slate-200/80 dark:border-white/10 shadow-inner"
              >
                <button
                  type="button"
                  class="preview-toolbar-btn text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40"
                  title="مسح المدخلات"
                  @click="requestClearPreview"
                >
                  <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M3 6h18M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2m3 0v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6h14zM10 11v6M14 11v6" />
                  </svg>
                </button>
                <button
                  type="button"
                  class="preview-toolbar-btn text-slate-700 dark:text-slate-300"
                  title="طباعة"
                  :disabled="!activeTemplate"
                  @click="printChequeDataOnly"
                >
                  <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M6 9V2h12v7M6 18H4a2 2 0 01-2-2v-5a2 2 0 012-2h16a2 2 0 012 2v5a2 2 0 01-2 2h-2" />
                    <rect x="6" y="14" width="12" height="8" />
                  </svg>
                </button>
                <button
                  type="button"
                  class="preview-toolbar-btn text-slate-700 dark:text-slate-300"
                  title="تصغير"
                  @click="previewScale = Math.max(0.75, previewScale - 0.1)"
                >
                  <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="11" cy="11" r="8" />
                    <path d="M21 21l-4.35-4.35M8 11h6" />
                  </svg>
                </button>
                <button
                  type="button"
                  class="preview-toolbar-btn text-indigo-600 dark:text-indigo-400"
                  title="تكبير"
                  @click="previewScale = Math.min(1.55, previewScale + 0.1)"
                >
                  <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="11" cy="11" r="8" />
                    <path d="M21 21l-4.35-4.35M11 8v6M8 11h6" />
                  </svg>
                </button>
              </div>
            </div>

            <div
              class="preview-stage-bg p-3 sm:p-4 lg:p-5 border-t border-slate-100/80 dark:border-white/[0.04]"
            >
              <div
                class="flex justify-center overflow-auto max-h-[min(88vh,820px)] min-h-0 p-2 sm:p-4 custom-scrollbar"
              >
                <div
                  class="origin-top transition-transform duration-300 ease-out will-change-transform"
                  :style="{ transform: `scale(${previewScale})` }"
                >
                  <div class="cheque-float-mat w-full max-w-full min-w-0 perspective-[1200px] rounded-2xl p-3 sm:p-5 lg:p-6">
                    <div
                      class="relative w-full rounded-lg border-2 border-black dark:border-slate-950 overflow-hidden bg-white transition-all duration-500 shadow-[0_20px_50px_-15px_rgba(15,23,42,0.35),0_0_0_1px_rgba(0,0,0,0.08)]"
                      :style="{
                        aspectRatio: '2.5/1',
                        backgroundImage: activeTemplate?.image ? `url(${activeTemplate.image})` : 'none',
                        backgroundSize: 'contain',
                        backgroundRepeat: 'no-repeat',
                        backgroundPosition: 'center',
                        backgroundColor: '#ffffff',
                        minHeight: 'min(42vw, 320px)',
                      }"
                    >
                      <div
                        v-for="(f, key) in activeTemplate?.fields"
                        :key="key"
                        v-show="f.enabled"
                        class="cheque-preview-font cheque-field-box absolute flex min-h-0 min-w-0 z-[2] overflow-hidden"
                        :class="previewFieldClasses(key)"
                        :style="previewFieldStyle(key, f)"
                      >
                        <span
                          class="block w-full min-w-0 max-w-full text-center px-0.5 box-border"
                          :class="previewSpanClasses(key)"
                          :style="previewSpanDynamicStyle(key)"
                          :dir="key === 'amount_figures' ? 'ltr' : dir"
                        >{{ getPreviewValue(key) }}</span>
                      </div>

                      <div
                        v-if="!activeTemplate"
                        class="absolute inset-0 flex items-center justify-center bg-slate-800/60 backdrop-blur-[2px]"
                      >
                        <p class="text-xs font-black text-white/95 uppercase tracking-[0.15em] text-center px-4">
                          اختر البنك لعرض النموذج والمعاينة
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- تفاصيل الشيك (أضيق — يمين الشاشة) -->
        <aside class="xl:col-span-3 space-y-5" :dir="dir">
          <div
            class="surface-panel rounded-[1.25rem] border border-slate-200/90 dark:border-white/10 p-4 sm:p-5 shadow-md sticky top-4"
          >
            <h2 class="text-lg font-black text-page-title border-b border-slate-200/80 dark:border-white/10 pb-3 mb-4">
              تفاصيل الشيك
            </h2>

            <div class="space-y-4">
              <div class="space-y-2">
                <label class="text-[10px] font-black text-slate-500 uppercase tracking-wider">البنك المصدر</label>
                <div class="relative">
                  <select
                    v-model.number="form.bank_id"
                    @change="onBankChange"
                    class="w-full px-4 py-3.5 rounded-xl text-sm font-bold text-page-title bg-white border border-slate-200 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 transition-all appearance-none cursor-pointer dark:bg-slate-950 dark:border-white/10"
                  >
                    <option :value="null" disabled>اختر البنك</option>
                    <option v-for="b in banks" :key="b.id" :value="b.id">{{ b.name }}</option>
                  </select>
                  <div class="absolute left-4 top-1/2 -translate-y-1/2 pointer-events-none text-slate-500">
                    <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                      <polyline points="6 9 12 15 18 9" />
                    </svg>
                  </div>
                </div>
              </div>

              <div class="space-y-2">
                <label class="text-[10px] font-black text-slate-500 uppercase tracking-wider flex items-center gap-2">
                  الدفتر / الرقم الحالي
                  <svg class="w-3.5 h-3.5 text-slate-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="11" width="18" height="11" rx="2" />
                    <path d="M7 11V7a5 5 0 0110 0v4" />
                  </svg>
                </label>
                <div class="relative">
                  <select
                    v-model.number="form.cheque_book_id"
                    :disabled="!form.bank_id || filteredBooks.length === 0"
                    class="w-full px-4 py-3.5 rounded-xl text-xs font-bold bg-slate-50 border border-slate-200 outline-none appearance-none dark:bg-slate-950/80 dark:border-white/10"
                    :class="
                      !form.bank_id || filteredBooks.length === 0
                        ? 'opacity-60 cursor-not-allowed text-slate-500'
                        : 'cursor-pointer text-page-title focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20'
                    "
                  >
                    <option :value="null" disabled>{{ !form.bank_id ? 'اختر البنك أولاً' : 'اختر دفتر الشيكات' }}</option>
                    <option v-for="book in filteredBooks" :key="book.id" :value="book.id">
                      {{ book.book_name }} — {{ book.current_number }} / {{ book.end_number }}
                    </option>
                  </select>
                  <div class="absolute left-4 top-1/2 -translate-y-1/2 pointer-events-none text-slate-500">
                    <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                      <polyline points="6 9 12 15 18 9" />
                    </svg>
                  </div>
                </div>
              </div>

              <div class="space-y-2">
                <label class="text-[10px] font-black text-slate-500 uppercase tracking-wider">المستفيد</label>
                <div class="relative">
                  <select
                    v-model.number="form.supplier_id"
                    class="w-full px-4 py-3.5 rounded-xl text-sm font-bold text-page-title bg-white border border-slate-200 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 appearance-none cursor-pointer dark:bg-slate-950 dark:border-white/10"
                  >
                    <option :value="null" disabled>اختر المستفيد</option>
                    <option v-for="s in suppliers" :key="s.id" :value="s.id">{{ s.name }}</option>
                  </select>
                  <div class="absolute left-4 top-1/2 -translate-y-1/2 pointer-events-none text-slate-500">
                    <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                      <polyline points="6 9 12 15 18 9" />
                    </svg>
                  </div>
                </div>
              </div>

              <div class="space-y-2">
                <label class="text-[10px] font-black text-slate-500 uppercase tracking-wider">المبلغ</label>
                <div class="relative flex rounded-xl border border-slate-200 overflow-hidden bg-white dark:bg-slate-950 dark:border-white/10 focus-within:ring-2 focus-within:ring-indigo-500/25 focus-within:border-indigo-500">
                  <span
                    class="shrink-0 px-3 flex items-center text-[10px] font-black text-slate-500 bg-slate-50 border-l border-slate-200 dark:bg-slate-900/80 dark:border-white/10"
                  >
                    EGP
                  </span>
                  <input
                    v-model.number="form.amount"
                    type="number"
                    step="0.01"
                    placeholder="0.00"
                    @focus="focusedField = 'amount_figures'"
                    @blur="focusedField = null"
                    class="flex-1 min-w-0 py-3.5 px-4 text-xl font-black text-page-title text-right outline-none bg-transparent placeholder:text-slate-400"
                  />
                </div>
              </div>

              <div class="space-y-2">
                <div class="flex items-center justify-between gap-2">
                  <label class="text-[10px] font-black text-slate-500 uppercase tracking-wider">المبلغ كتابة</label>
                  <div class="flex rounded-lg border border-slate-200 overflow-hidden dark:border-white/10">
                    <button
                      type="button"
                      @click="selectedLang = 'ar'"
                      :class="[
                        'px-2.5 py-1 text-[9px] font-black transition-colors',
                        selectedLang === 'ar'
                          ? 'bg-indigo-600 text-white'
                          : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400',
                      ]"
                    >
                      عربي
                    </button>
                    <button
                      type="button"
                      @click="selectedLang = 'en'"
                      :class="[
                        'px-2.5 py-1 text-[9px] font-black transition-colors',
                        selectedLang === 'en'
                          ? 'bg-indigo-600 text-white'
                          : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400',
                      ]"
                    >
                      EN
                    </button>
                  </div>
                </div>
                <div
                  class="rounded-xl border border-indigo-200/60 bg-indigo-50/50 dark:bg-indigo-950/20 dark:border-indigo-500/20 px-4 py-3 min-h-[72px] flex items-center justify-center text-center"
                >
                  <p
                    :class="[
                      'text-sm font-bold leading-relaxed transition-colors',
                      amountTextAr ? 'text-page-title' : 'text-slate-400 italic dark:text-slate-600',
                    ]"
                  >
                    {{ amountTextAr || 'يُحدَّد تلقائياً عند إدخال المبلغ' }}
                  </p>
                </div>
              </div>

              <BaseInput
                v-model="form.issue_date"
                type="date"
                label="تاريخ الصرف"
                @focus="focusedField = 'date'"
                @blur="focusedField = null"
                class="[&_label]:text-[10px] [&_label]:font-black [&_label]:uppercase [&_label]:tracking-wider [&_input]:rounded-xl [&_input]:py-3"
              />

              <div class="flex flex-col sm:flex-row gap-3 pt-2">
                <button
                  type="button"
                  @click="submitCheque"
                  :disabled="saving || !isFormValid"
                  class="flex-1 order-2 sm:order-1 px-5 py-4 rounded-xl text-[11px] font-black border border-slate-200 bg-white text-slate-700 hover:bg-slate-50 transition-all disabled:opacity-45 dark:bg-slate-900 dark:border-white/10 dark:text-slate-300"
                >
                  حفظ كمسودة
                </button>
                <button
                  type="button"
                  @click="handleIssueAndPrint"
                  :disabled="saving || !isFormValid"
                  class="flex-1 order-1 sm:order-2 inline-flex items-center justify-center gap-2 px-5 py-4 rounded-xl text-[11px] font-black text-white bg-indigo-600 hover:bg-indigo-500 shadow-lg shadow-indigo-600/25 transition-all disabled:opacity-45 disabled:pointer-events-none"
                >
                  <svg v-if="saving" class="w-5 h-5 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                    <path d="M21 12a9 9 0 11-6.219-8.56" />
                  </svg>
                  <svg v-else class="w-5 h-5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                    <path d="M9 11l3 3L22 4" />
                    <path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11" />
                  </svg>
                  اعتماد الشيك وطباعة
                </button>
              </div>
            </div>
          </div>
        </aside>
      </div>

      <!-- Bottom KPI strip -->
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div
          class="surface-panel rounded-2xl border border-slate-200/90 dark:border-white/10 p-4 flex items-center gap-4 shadow-sm"
        >
          <div class="w-11 h-11 rounded-xl bg-indigo-500/10 flex items-center justify-center text-indigo-600 dark:text-indigo-400">
            <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2v20M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6" />
            </svg>
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-[10px] font-black text-slate-500 uppercase tracking-wider">حد الإصدار (تقديري)</p>
            <div class="mt-2 h-2 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
              <div
                class="h-full rounded-full bg-indigo-600 transition-all duration-500"
                :style="{ width: dailyIssuancePct + '%' }"
              />
            </div>
            <p class="text-[11px] font-bold text-page-sub mt-1.5">
              {{ todayIssuedCount }} / {{ dailyIssuanceCap }} اليوم
            </p>
          </div>
        </div>
        <div
          class="surface-panel rounded-2xl border border-slate-200/90 dark:border-white/10 p-4 flex items-center gap-4 shadow-sm"
        >
          <div class="w-11 h-11 rounded-xl bg-amber-500/10 flex items-center justify-center text-amber-600">
            <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01" />
            </svg>
          </div>
          <div>
            <p class="text-[10px] font-black text-slate-500 uppercase tracking-wider">قائمة الانتظار</p>
            <p class="text-lg font-black text-page-title tabular-nums mt-0.5">{{ pendingApprovalCount }} شيكًا</p>
          </div>
        </div>
        <div
          class="surface-panel rounded-2xl border border-slate-200/90 dark:border-white/10 p-4 flex items-center gap-4 shadow-sm"
        >
          <div class="w-11 h-11 rounded-xl bg-emerald-500/10 flex items-center justify-center text-emerald-600">
            <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z" />
              <path d="M9 22V12h6v10" />
            </svg>
          </div>
          <div class="min-w-0">
            <p class="text-[10px] font-black text-slate-500 uppercase tracking-wider">الرصيد الكلي (البنوك)</p>
            <p class="text-lg font-black text-page-title tabular-nums mt-0.5 truncate">
              {{ totalBanksBalance != null ? formatKpiCurrency(totalBanksBalance) : '—' }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import api from '@/core/api/client'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useAuthStore } from '@/store/auth'

const { dir } = useLocaleDir()
const authStore = useAuthStore()
const saving = ref(false)
const banks = ref([])
const suppliers = ref([])
const chequeBooks = ref([])
const amountTextAr = ref('')
const focusedField = ref(null)
const selectedLang = ref('ar')
const previewScale = ref(1.08)
const dashboardOverview = ref(null)
const chequesList = ref([])

/** سقف يومي افتراضي للعرض فقط — يمكن لاحقاً ربطه بإعدادات الشركة */
const dailyIssuanceCap = 50

const form = ref({
  bank_id: null,
  template_idx: 0,
  supplier_id: null,
  amount: 0,
  issue_date: new Date().toISOString().split('T')[0],
  cheque_number: '',
  cheque_book_id: null,
})

const selectedBankName = computed(() => banks.value.find((b) => b.id === form.value.bank_id)?.name || '')
const selectedBankTemplates = computed(() => banks.value.find((b) => b.id === form.value.bank_id)?.templates || [])
const filteredBooks = computed(() =>
  chequeBooks.value.filter(
    (book) =>
      book.bank_id === form.value.bank_id && book.is_active && Number(book.current_number) <= Number(book.end_number),
  ),
)
const activeTemplate = computed(() => {
  const t = selectedBankTemplates.value[form.value.template_idx]
  if (t && typeof t.fields === 'string') {
    try {
      t.fields = JSON.parse(t.fields)
    } catch (e) {}
  }
  return t || null
})
/** اسم القالب للعرض بجانب العنوان (مثل المرجع: «قالب: Corporate V2») */
const activeTemplateName = computed(() => {
  const t = activeTemplate.value
  if (!t) return ''
  const n = (t.name && String(t.name).trim()) || ''
  return n || `قالب ${form.value.template_idx + 1}`
})
const selectedSupplierName = computed(() => suppliers.value.find((s) => s.id === form.value.supplier_id)?.name || '')

const isFormValid = computed(
  () => form.value.bank_id && form.value.supplier_id && form.value.amount > 0 && form.value.issue_date,
)

const kycVerified = computed(() => !!form.value.supplier_id)
const fundsVerified = computed(() => !!form.value.bank_id && Number(form.value.amount) > 0)

const todayIso = () => new Date().toISOString().split('T')[0]
const todayIssuedCount = computed(
  () => chequesList.value.filter((c) => c.issue_date === todayIso()).length,
)
const dailyIssuancePct = computed(() =>
  Math.min(100, Math.round((todayIssuedCount.value / dailyIssuanceCap) * 100)),
)

const pendingApprovalCount = computed(() => dashboardOverview.value?.kpis?.pending_approval_count ?? 0)
const totalBanksBalance = computed(() => {
  const rows = dashboardOverview.value?.bank_distribution
  if (!rows || !rows.length) return null
  return rows.reduce((s, r) => s + (Number(r.balance) || 0), 0)
})

const formatKpiCurrency = (val) => {
  const n = Number(val) || 0
  return new Intl.NumberFormat('ar-EG', { maximumFractionDigits: 0 }).format(n) + ' ج.م'
}

const fetchInitialData = async () => {
  try {
    const [banksRes, suppliersRes, booksRes, overviewRes, chequesRes] = await Promise.all([
      api.get('/banks'),
      api.get('/suppliers'),
      api.get('/cheque-books'),
      api.get('/dashboard/overview').catch(() => ({ data: null })),
      api.get('/cheques').catch(() => ({ data: [] })),
    ])
    banks.value = banksRes.data
    suppliers.value = suppliersRes.data
    chequeBooks.value = booksRes.data
    dashboardOverview.value = overviewRes.data
    chequesList.value = Array.isArray(chequesRes.data) ? chequesRes.data : []
  } catch (err) {
    console.error('Fetch error:', err)
  }
}

const submitCheque = async () => {
  if (!isFormValid.value) return false
  saving.value = true
  try {
    const payload = { ...form.value, amount_text_ar: amountTextAr.value }
    await api.post('/cheques', null, { params: payload })
    return true
  } catch (err) {
    alert(err.response?.data?.detail || 'فشل إصدار الشيك')
    return false
  } finally {
    saving.value = false
  }
}

const handleIssueAndPrint = async () => {
  const success = await submitCheque()
  if (success) {
    printChequeDataOnly()
    alert('تم ترحيل العملية بنجاح وإرسالها للطباعة')
    resetForm()
    fetchInitialData()
  }
}

const PREVIEW_FONT_SCALE = 1.4

const previewFontPx = (fontSize) => {
  const n = Number(fontSize)
  const base = Number.isFinite(n) && n > 0 ? n : 14
  return Math.max(12, Math.round(base * PREVIEW_FONT_SCALE))
}

const previewFontForField = (f, key) => {
  const base = previewFontPx(f.fontSize)
  const text = String(getPreviewValue(key) ?? '')
  const len = text.length

  if (key === 'amount_figures') {
    /** يبقى المبلغ داخل صندوق الحقل — تقليل الخط بقوة مع طول السلسلة (أرقام عربية/إنجليزية) */
    const minFig = 6
    if (len <= 0) return Math.max(minFig, Math.round(base * 0.85))
    if (len <= 12) return Math.max(minFig, Math.round(base * 0.92))
    const scale = Math.max(0.22, Math.min(1, 11 / len))
    return Math.max(minFig, Math.round(base * scale))
  }

  if (key === 'amount_words') {
    /** التفقيط الطويل: تقليل تدريجي حتى لا يخرج عن منطقة الحقل */
    const minWords = 7
    let scale = 1
    if (len > 160) scale = 0.32
    else if (len > 130) scale = 0.38
    else if (len > 100) scale = 0.46
    else if (len > 80) scale = 0.55
    else if (len > 60) scale = 0.64
    else if (len > 45) scale = 0.74
    else if (len > 35) scale = 0.82
    else if (len > 28) scale = 0.9
    return Math.max(minWords, Math.round(base * scale))
  }

  if (len <= 14) return base
  if (len <= 22) return Math.max(10, Math.round(base * 0.88))
  if (len <= 34) return Math.max(10, Math.round(base * 0.78))
  return Math.max(9, Math.round(base * 0.7))
}

const previewFieldClasses = (key) => {
  if (key === 'amount_words') return 'items-start justify-center pt-0.5'
  return 'items-center justify-center'
}

const previewFieldStyle = (key, f) => {
  const isFocus = focusedField.value === key
  const base = {
    top: (f.top / 3.8).toFixed(2) + '%',
    left: (f.left / 9).toFixed(2) + '%',
    width: (f.width / 9).toFixed(2) + '%',
    height: (f.height / 3.8).toFixed(2) + '%',
    fontSize: previewFontForField(f, key) + 'px',
    /** لا نكبّر بالـ scale حتى لا يخرج النص عن الحدود */
    transform: key === 'amount_figures' || key === 'amount_words' ? 'none' : isFocus ? 'scale(1.03)' : 'none',
  }
  if (key === 'amount_figures') {
    base.color = isFocus ? '#312e81' : '#1d4ed8'
    base.textShadow = isFocus ? '0 0 1px rgba(255,255,255,0.45)' : 'none'
  } else {
    base.color = isFocus ? '#3730a3' : undefined
    base.textShadow = isFocus ? '0 1px 0 rgba(255,255,255,0.6)' : 'none'
  }
  return base
}

const previewSpanClasses = (key) => {
  if (key === 'amount_figures') {
    return 'font-mono font-semibold tabular-nums tracking-tight max-h-full overflow-hidden whitespace-nowrap'
  }
  if (key === 'amount_words') {
    return 'leading-[1.2] break-words whitespace-normal hyphens-auto font-bold max-h-full min-h-0 overflow-hidden text-slate-900 dark:text-slate-100'
  }
  return 'leading-tight drop-shadow-[0_0.5px_0_rgba(255,255,255,0.35)] font-bold max-h-full overflow-hidden'
}

/** تصغير إضافي للمبلغ الرقمي الطويل داخل صندوق الحقل */
const previewSpanDynamicStyle = (key) => {
  if (key !== 'amount_figures') return {}
  const t = String(getPreviewValue(key) ?? '')
  const len = t.length
  if (len <= 15) return {}
  const s = Math.max(0.4, Math.min(1, 13 / len))
  return { transform: `scale(${s})`, transformOrigin: 'center center' }
}

const escapeHtml = (s) =>
  String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')

const printChequeDataOnly = () => {
  if (!activeTemplate.value) return alert('برجاء إعداد نموذج معايرة أولاً')
  const fields = activeTemplate.value.fields
  const win = window.open('', '_blank')
  const pageDir = authStore.locale === 'ar' ? 'rtl' : 'ltr'
  let html = `<html><head><title>Print</title><style>
      body { margin: 0; padding: 0; direction: ${pageDir}; font-family: sans-serif; }
      .stage { position: relative; width: 210mm; height: 95mm; overflow: visible; background: white; }
      .field { position: absolute; font-weight: bold; color: #1e293b; display: flex; overflow: visible; }
      .field.figures { align-items: center; justify-content: center; }
      .field.figures .inner { white-space: nowrap; direction: ltr; text-align: center; width: 100%; }
      .field.words { align-items: flex-start; justify-content: center; }
      .field.words .inner { white-space: normal; word-break: break-word; text-align: center; width: 100%; line-height: 1.2; }
      @media print { @page { size: 210mm 95mm; margin: 0; } }
   </style></head><body onload="window.print(); window.close();">`
  html += `<div class="stage">`
  for (const key in fields) {
    if (fields[key].enabled) {
      const f = fields[key]
      const fs = previewFontForField(f, key)
      const cls = key === 'amount_figures' ? 'field figures' : key === 'amount_words' ? 'field words' : 'field figures'
      const innerDir = key === 'amount_figures' ? 'ltr' : pageDir
      html += `<div class="${cls}" style="top:${f.top}px; left:${f.left}px; width:${f.width}px; height:${f.height}px; font-size:${fs}px;"><div class="inner" dir="${innerDir}">${escapeHtml(getPreviewValue(key))}</div></div>`
    }
  }
  html += `</div></body></html>`
  win.document.write(html)
  win.document.close()
}

const tafqitEn = (n) => {
  if (n === 0) return ''
  const units = [
    '',
    'One',
    'Two',
    'Three',
    'Four',
    'Five',
    'Six',
    'Seven',
    'Eight',
    'Nine',
    'Ten',
    'Eleven',
    'Twelve',
    'Thirteen',
    'Fourteen',
    'Fifteen',
    'Sixteen',
    'Seventeen',
    'Eighteen',
    'Nineteen',
  ]
  const tens = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']
  const enUnder1000 = (num) => {
    if (num < 20) return units[num]
    if (num < 100) return tens[Math.floor(num / 10)] + (num % 10 !== 0 ? '-' + units[num % 10] : '')
    if (num < 1000) {
      const h = Math.floor(num / 100)
      const r = num % 100
      const head = units[h] + ' Hundred'
      return r ? head + ' and ' + enUnder1000(r) : head
    }
    return String(num)
  }
  const enUnder1M = (num) => {
    if (num < 1000) return enUnder1000(num)
    const th = Math.floor(num / 1000)
    const r = num % 1000
    const head = enUnder1000(th) + ' Thousand'
    return r ? head + ' ' + enUnder1000(r) : head
  }
  const enInteger = (num) => {
    if (num === 0) return 'Zero'
    const millions = Math.floor(num / 1000000)
    const rest = num % 1000000
    if (millions === 0) return enUnder1M(num)
    const mil = millions === 1 ? 'One Million' : enUnder1000(millions) + ' Million'
    if (rest === 0) return mil
    return mil + ' ' + enUnder1M(rest)
  }
  const parts = n.toString().split('.')
  const integerPart = parseInt(parts[0], 10)
  const decimalPart = parts[1] ? parseInt(parts[1].substring(0, 2), 10) : 0
  let result = enInteger(integerPart) + ' Egyptian Pounds'
  if (decimalPart > 0) result += ' and ' + enUnder1000(decimalPart) + ' Piastres'
  return 'Only ' + result + ' only.'
}

const tafqitAr = (n) => {
  if (n <= 0) return ''
  const units = ['', 'واحد', 'اثنان', 'ثلاثة', 'أربعة', 'خمسة', 'ستة', 'سبعة', 'ثمانية', 'تسعة', 'عشرة', 'أحد عشر', 'اثنا عشر']
  const tens = ['', 'عشرة', 'عشرون', 'ثلاثون', 'أربعون', 'خمسون', 'ستون', 'سبعون', 'ثمانون', 'تسعون']
  const hundreds = ['', 'مائة', 'مائتان', 'ثلاثمائة', 'أربعمائة', 'خمسمائة', 'ستمائة', 'سبعمائة', 'ثمانمائة', 'تسعمائة']

  const arUnder1000 = (num) => {
    if (num <= 0) return ''
    if (num <= 12) return units[num]
    if (num < 20) return units[num % 10] + ' عشر'
    if (num < 100) {
      const u = num % 10
      const t = Math.floor(num / 10)
      return u === 0 ? tens[t] : units[u] + (t === 1 ? ' ' : ' و') + tens[t]
    }
    if (num < 1000) {
      const h = Math.floor(num / 100)
      const r = num % 100
      return r === 0 ? hundreds[h] : hundreds[h] + ' و' + arUnder1000(r)
    }
    return String(num)
  }

  const arThousandsWord = (th) => {
    if (th === 0) return ''
    if (th === 1) return 'ألف'
    if (th === 2) return 'ألفان'
    if (th >= 3 && th <= 10) return arUnder1000(th) + ' آلاف'
    if (th >= 11 && th <= 99) return arUnder1000(th) + ' ألفاً'
    return arUnder1000(th) + ' ألف'
  }

  const arUnder1M = (num) => {
    if (num === 0) return ''
    if (num < 1000) return arUnder1000(num)
    const th = Math.floor(num / 1000)
    const r = num % 1000
    const head = arThousandsWord(th)
    if (r === 0) return head
    return head + ' و' + arUnder1000(r)
  }

  const arMillionsWord = (m) => {
    if (m === 0) return ''
    if (m === 1) return 'مليون'
    if (m === 2) return 'مليونان'
    if (m >= 3 && m <= 10) return arUnder1000(m) + ' ملايين'
    if (m >= 11 && m <= 99) return arUnder1000(m) + ' مليوناً'
    if (m >= 100 && m <= 999) return arUnder1000(m) + ' مليون'
    return arUnder1000(m) + ' مليون'
  }

  const arIntegerWords = (num) => {
    if (num === 0) return 'صفر'
    const millions = Math.floor(num / 1000000)
    const rest = num % 1000000
    const parts = []
    if (millions > 0) parts.push(arMillionsWord(millions))
    if (rest > 0) parts.push(arUnder1M(rest))
    return parts.join(' و')
  }

  const parts = n.toFixed(2).split('.')
  const integerPart = parseInt(parts[0], 10)
  const decimalPart = parseInt(parts[1], 10)
  let result = arIntegerWords(integerPart) + ' جنيه مصري'
  if (decimalPart > 0) result += ' و ' + arUnder1000(decimalPart) + ' قرشاً'
  return 'فقط وقدره ' + result + ' لا غير'
}

const recalculateWords = () => {
  amountTextAr.value = form.value.amount > 0 ? (selectedLang.value === 'ar' ? tafqitAr(form.value.amount) : tafqitEn(form.value.amount)) : ''
}

const AR_DIGITS = ['٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩']
const toArDigits = (n) => String(n).replace(/\d/g, (ch) => AR_DIGITS[Number(ch)] ?? ch)
const formatDateByLang = (dateStr) => {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  if (selectedLang.value === 'en') return d.toLocaleDateString('en-US', { day: '2-digit', month: 'long', year: 'numeric' })
  return toArDigits(d.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit', year: 'numeric' }).replace(/\//g, ' / '))
}

const getPreviewValue = (key) => {
  if (key === 'date') return formatDateByLang(form.value.issue_date)
  if (key === 'payee') return selectedSupplierName.value || (selectedLang.value === 'ar' ? 'مستلم الشيك' : 'Payee Name')
  if (key === 'amount_words') return amountTextAr.value || (selectedLang.value === 'ar' ? 'المبلغ كتابة...' : 'Amount in words...')
  if (key === 'amount_figures') {
    const raw = form.value.amount
    const num = typeof raw === 'string' ? parseFloat(String(raw).replace(/,/g, '')) : Number(raw)
    if (!Number.isFinite(num) || num <= 0) {
      return selectedLang.value === 'ar' ? toArDigits('0.00') : '0.00'
    }
    const fig = formatAmountFiguresPreview(num)
    return selectedLang.value === 'ar' ? toArDigits(fig) : fig
  }
  return ''
}

const resetForm = () => {
  form.value = {
    bank_id: null,
    template_idx: 0,
    supplier_id: null,
    amount: 0,
    issue_date: new Date().toISOString().split('T')[0],
    cheque_number: '',
    cheque_book_id: null,
  }
  amountTextAr.value = ''
}

const requestClearPreview = () => {
  if (!confirm('مسح البيانات المدخلة في النموذج؟')) return
  resetForm()
}
const formatAmountFiguresPreview = (val) =>
  new Intl.NumberFormat('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
    useGrouping: false,
  }).format(val)
const onBankChange = () => {
  form.value.template_idx = 0
  form.value.cheque_book_id = filteredBooks.value[0]?.id ?? null
}

watch(() => form.value.amount, () => recalculateWords())
watch(() => selectedLang.value, () => recalculateWords())
onMounted(fetchInitialData)
</script>

<style scoped>
input[type='date']::-webkit-calendar-picker-indicator {
  filter: invert(0.8);
  cursor: pointer;
}
select {
  background-image: none;
}
.custom-scrollbar-x::-webkit-scrollbar {
  height: 6px;
}
.custom-scrollbar-x::-webkit-scrollbar-thumb {
  background: rgba(79, 70, 229, 0.25);
  border-radius: 10px;
}

/* خلفية شبكة نقطية كمرجع التصميم — وضوح دون تشويش */
.preview-stage-bg {
  background-color: #eef2f6;
  background-image: radial-gradient(circle at 1px 1px, rgb(148 163 184 / 0.28) 1px, transparent 0);
  background-size: 18px 18px;
}
.dark .preview-stage-bg {
  background-color: #0c1222;
  background-image: radial-gradient(circle at 1px 1px, rgb(71 85 105 / 0.35) 1px, transparent 0);
}

/* بطاقة بيضاء تحت الشيك لإبراز الظل والارتفاع */
.cheque-float-mat {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, rgba(248, 250, 252, 0.95) 100%);
  box-shadow:
    0 1px 0 rgba(15, 23, 42, 0.04),
    inset 0 1px 0 rgba(255, 255, 255, 0.9);
}
.dark .cheque-float-mat {
  background: linear-gradient(180deg, rgba(30, 41, 59, 0.6) 0%, rgba(15, 23, 42, 0.85) 100%);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.04);
}

.cheque-preview-font {
  font-family: 'Tajawal', ui-sans-serif, system-ui, sans-serif;
  -webkit-font-smoothing: antialiased;
  text-rendering: geometricPrecision;
}

.cheque-field-box {
  box-sizing: border-box;
}

.preview-toolbar-btn {
  @apply inline-flex items-center justify-center w-9 h-9 rounded-lg bg-white border border-slate-200/90 shadow-sm transition-colors disabled:opacity-40 disabled:pointer-events-none dark:bg-slate-900 dark:border-white/10;
}
.preview-toolbar-btn:hover:not(:disabled) {
  @apply bg-slate-50 dark:bg-slate-800;
}
</style>
