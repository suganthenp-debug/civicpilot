import react from '@vitejs/plugin-react';export default {plugins:[react()],envDir:'..',server:{port:5173,strictPort:true,proxy:{'/api':'http://127.0.0.1:8000'}}}
