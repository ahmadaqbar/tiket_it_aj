import sys, time, subprocess, uno
from com.sun.star.beans import PropertyValue
def pv(n,v):
    p=PropertyValue(); p.Name=n; p.Value=v; return p
src, out_docx, out_pdf = sys.argv[1:4]
proc=subprocess.Popen(['soffice','--headless','--invisible','--nologo','--norestore','-env:UserInstallation=file:///tmp/lo_um','--accept=socket,host=127.0.0.1,port=2083;urp;'])
ctx=None
for _ in range(60):
    try:
        local=uno.getComponentContext(); r=local.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver',local)
        ctx=r.resolve('uno:socket,host=127.0.0.1,port=2083;urp;StarOffice.ComponentContext'); break
    except Exception: time.sleep(1)
desk=ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop',ctx)
doc=desk.loadComponentFromURL(uno.systemPathToFileUrl(src),'_blank',0,(pv('Hidden',True),))
for _ in range(2):
    idx=doc.getDocumentIndexes()
    for i in range(idx.getCount()): idx.getByIndex(i).update()
    doc.getTextFields().refresh(); doc.refresh()
doc.storeToURL(uno.systemPathToFileUrl(out_docx),(pv('FilterName','MS Word 2007 XML'),))
doc.storeToURL(uno.systemPathToFileUrl(out_pdf),(pv('FilterName','writer_pdf_Export'),))
print('indexes',doc.getDocumentIndexes().getCount())
doc.close(True)
try: desk.terminate()
except Exception: pass
proc.wait(timeout=30)
