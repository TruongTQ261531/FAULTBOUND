const html=require('fs').readFileSync(process.argv[2],'utf8')
const nodes={};const document={getElementById(id){return nodes[id]??={setAttribute(){},value:2}},querySelector(){return nodes.svg??={}}}
eval(html.split('<script>')[1].split('</script>')[0]+";for(let m of ['APFDc','APFD'])for(let i=1;i<=18;i++){get('k').value=i;draw(m);if(nodes.svg.innerHTML.includes('NaN')||!nodes.read.textContent.startsWith('k = '+i+' ·'))throw Error();if(i===2)console.log(nodes.read.textContent)}")
