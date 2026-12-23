---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5-base-main
commit: d227937d8ce7f087a0b7b69120702bf0dfa37f36
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-23
---
# Review de devops: release-0.50.5 (base do CI no teste dos rotulados)

## Achados
- A1 (recomendado) tests/test_catraca.py:5149 · o teste só falhava com a base main, que aparece só no PR homolog para main; isolar as variáveis do Actions na classe base dos testes, para a base do CI não mudar o resultado conforme o degrau.

## Detalhes
Aprovado. O PR 1676 muda uma linha de `tests/test_catraca.py`: a chamada no modo regras passa `GITHUB_BASE_REF` vazio. `tests/catraca.py`, `.github/`, `Dockerfile*`, `compose*`, IaC, versão e `CHANGELOG.md` não mudam.

Afrouxamento real: não. Nenhuma asserção nem valor esperado mudou, e a conferência da lista da main (`conferir_lista_da_main`) segue igual; o ramo com `GITHUB_BASE_REF=main` continua exercitado pelos testes de `ListaDaMain`. A `catraca` passou no PR sem rótulo.

- ci: d227937d8ce7f087a0b7b69120702bf0dfa37f36 verde

Run 51348176559: suíte 3.12 partes 1 a 10, teto de pulados, passos, verificações longas, python 3.14, pareceres, `catraca` e `catraca (conferência)` em success; os pulados são os jobs de push na develop.

### A suíte nas três bases
- Com o conserto, `RotuladosDaLeva` e `ListaDaMain` (27 testes, à mão) passaram com `GITHUB_BASE_REF` vazio, develop, homolog e main.
- Contraprova em cópia descartável, sem o conserto: o teste passa com develop e homolog e falha só com main, com a mesma asserção do run 51340756144 (PR 1674). Causa: ambiente do teste, não intermitência, rede nem token.
- No run 51340756144, com base main nas 10 partes, só a parte 7 caiu, e a anotação dela traz só esse teste.

### A árvore nova nos PRs da homolog e da main
Sim, a suíte roda inteira nos dois, além dos pushes na homolog e na main. `scripts/arvore-testada.py` só pula com um commit de mesma árvore provado por push na develop. A head desta branch nunca teve push na develop, e o merge na develop terá outra árvore, porque a develop já traz o 1669 e o 1672 depois de 22b8db5b.

### Caminho da promoção
- Não trazer a develop para a branch: o `promocao/0.50.5` deve apontar para a head desta branch (d227937d mais os pareceres), não para o merge na develop, que levaria o 1669 e o fragmento dele em `changelog.d/`.
- O PR para a develop precisa entrar por merge commit, não squash: o degrau exige a head do `promocao/0.50.5` ancestral da develop.
- O PR 1674 (homolog para main) segue aberto e roda de novo quando a homolog avançar.

Ferramentas: `gh pr checks`, API de check-runs, `unittest` nas duas classes. Suíte inteira local não rodada. `actionlint` e `zizmor` não se aplicam (nenhum workflow no diff).

## Custo e rollback
Sem recurso novo (`R-CUSTO`); a promoção gasta os runs normais (PR e push da homolog, PR e push da main), com a suíte inteira. Volta: reverter o commit d227937d; só teste, sem migração.
