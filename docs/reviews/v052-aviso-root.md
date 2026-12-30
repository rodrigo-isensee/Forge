---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-aviso-root
commit: ba92d1f50def38d397cd3e8e4b9d310ac831120b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052 (E900.875, PR 1976)

## Parecer
Aprovado, sem achados. Os modos `--texto`, `--versoes` e `--vermelho` do `bin/forge-testes` passam a chamar o `avisar_root()` que a rodada dirigida e a completa já usavam.

- Uma vez por execução, só no stderr: há uma chamada por modo, fora de laço, e o teste novo conta uma ocorrência no stderr e nenhuma no stdout, comparando a rodada como root com a de uid comum.
- Prova do `--vermelho`: as linhas do stdout, a contagem e o código de saída não mudam; o aviso sai depois das recusas (base ilegível, árvore suja, módulo ausente) e antes da primeira cópia.
- Quem consome a saída: em `bin/`, `hooks/`, `scripts/`, `.githooks/` e `.github/`, a busca só achou o `bin/forge_pronto.py` chamando um dos três modos (`--texto`); ele decide pelo código de saída e só mostra o texto quando a checagem reprova.
- Exceção do `--versoes` (teste afetado, mas sem intérprete instalado: avisa sem rodar teste): aceitável. O texto do aviso segue verdadeiro, a falta do intérprete tem aviso próprio e o código continua 1. Evitá-la pediria outra condição para um caso que já reprova.
- Tamanho: 6 linhas mudadas em `bin/`, 2 delas de documentação; um comportamento só.

afrouxamento real: não. Nenhuma guarda, veredito, código de saída ou teste existente fica mais fraco; o diff só acrescenta um aviso, e no arquivo de teste a preparação comum foi movida para uma classe base sem perder caso.

Testes rodados aqui: só os dois módulos do brief, 26 testes, OK. A suíte e a mutação são as do CI do head.

- ci: ba92d1f50def38d397cd3e8e4b9d310ac831120b verde
- suíte: ba92d1f50def38d397cd3e8e4b9d310ac831120b rc=0 módulos=test_forge_testes_aviso_root,test_forge_testes_vermelho_k
