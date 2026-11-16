<template>
  <section class="list-page">
    <div class="page-heading">
      <div><h1><slot name="title" /></h1><p class="page-description"><slot name="description" /></p></div>
      <div class="page-actions"><slot name="actions" /></div>
    </div>
    <div class="content-panel">
      <div class="list-toolbar"><slot name="toolbar" /></div>
      <div class="table-content"><slot /></div>
      <footer class="list-footer"><slot name="footer" /></footer>
    </div>
  </section>
</template>
