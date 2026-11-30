window.QFPdfReady=import('/vendor/pdf.min.mjs').then(m=>{window.pdfjsLib=m;m.GlobalWorkerOptions.workerSrc='/vendor/pdf.worker.min.mjs';}).catch(()=>{});
