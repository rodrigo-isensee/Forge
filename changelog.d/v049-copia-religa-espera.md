### Alterado
- forge-copia clone --instalar: a primeira cópia de um lockfile deixa as dependências instaladas em espera, a promoção (deps --selar) as torna modelo e a cópia seguinte do mesmo lockfile as reaproveita por blocos; as pastas deps e deps-espera ficam fora do git do projeto por um .gitignore próprio, e lockfile sem conferência declarada (pnpm) não cria espera (COPIA-LEVE-DISCO corte K3, v049 E1.4000)

### Corrigido
- forge-copia deps --selar: a promoção interrompida no meio não trava mais a chave: a rodada seguinte tira a sobra .manifesto.novo e o modelo sem âncora, sem nunca ancorar a partir deles, e o --seco diz o mesmo (COPIA-LEVE-DISCO corte K3, v049 E1.4000)
