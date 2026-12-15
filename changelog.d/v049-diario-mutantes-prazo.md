### Corrigido
- Diário: cada spec do job `mutantes` roda sob prazo próprio (`timeout 900`); a spec lenta sai nomeada (`mutante sem fim em 900 s em: <spec>`) e marca o job falho, em vez de a parte sair `cancelled` nos 60 min; o resumo do passo ganha `spec <caminho> <n> s` por spec.
