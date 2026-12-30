---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-rascunho-primeiro-commit
commit: 8c982feae25cd3fcf336aeffd376fa6a709dd5a5
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 3
bugs_medios: 1
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, PR 2033 (PR em rascunho no primeiro commit, E900.1318)

Reprovado: o CI do head está vermelho por três defeitos do diff. O uso da ferramenta funciona nos caminhos pedidos.

afrouxamento real: não. A abertura deixa de esperar mutantes e catraca, mas o PR segue em rascunho e o CI roda os dois antes do merge.

CI lido no head 8c982feae25cd3fcf336aeffd376fa6a709dd5a5: `bateria` e as partes 2, 3 e 6 da suíte vermelhas; mutação das specs do diff, `catraca` e as demais partes verdes. Sem linha `ci:`.

## Achados

- A1 (bloqueante) agents/tech-lead.md:17 · A cláusula `em templates/projeto/docs/reviews/_modelo.md` foi encurtada; tests.test_modelos_citados cai em 2 testes (CI, parte 2; reproduzido).
- A2 (bloqueante) agents/tech-lead.md:26 · A frase `Antes do push` sumiu; tests.test_forge.VerificadoresDoAutor cai (CI, parte 3).
- A3 (bloqueante) tests/test_abrir_pr_primeiro_commit.py:20 · `git` com `env=self.env` sem o ponto único; tests.test_ambiente_git cai (CI, parte 6; reproduzido).
- A4 (recomendado) bin/forge-abrir-pr:329 · O sha da marca é lido depois das conferências: commit com push durante o `--revisao` sai como `pronto no head` sem ter sido conferido (reproduzido).
- A5 (recomendado) bin/forge-abrir-pr:64 · Linha do autor que começa com `Revisão: ainda não` ou `Revisão: pronto no head`, em qualquer ponto do corpo, é apagada (reproduzido).
- A6 (recomendado) bin/forge-abrir-pr:462 · Só o `--primeiro-commit` chama o `gh` com `GITHUB_TOKEN`; os outros modos o retiram antes (reproduzido com `gh` falso).

## Correção mínima (dono: autor da branch)

Provada em cópia descartável: os três vermelhos somem e `test_orcamento_instrucao` segue verde.

- A1: trocar ` (no Forge, sob ...)` pela redação da base, `; no repositório do próprio Forge, em ...`.
- A2: `**Antes do push do `--revisao`, o autor roda**`.
- Teto de caracteres do `tech-lead` (8615): restaurar a cláusula estoura. Couberam, com 8613, estes cortes: `(decisão do dono M8, 2026-10-24)` para `(M8)`; `que passa no teste do próprio módulo` para `com o teste do módulo verde`; `tudo conferido` para `conferido`; tirar `no head` de `gh pr ready só com pareceres aprovados no head`.
- A3: `env=sem_manutencao(self.env)` e o `from ambiente_git import sem_manutencao`.
- A4 (cartão, ou na mesma volta): guardar o head antes das conferências e recusar se mudou até a publicação.
- A5: ancorar a expressão só no topo do corpo (`\A`, sem `re.M`).
- A6: retirar o `GITHUB_TOKEN` antes do desvio do `--primeiro-commit`.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Caminho inteiro, corpo certo a cada passo | CT-01 | commits novos entre os passos | passou |
| Commit depois de `pronto` | CT-02 | marca de head antigo | passou com ressalva; A4 |
| `--revisao` com conferência vermelha | CT-03 | spec desatualizada | passou |
| `--primeiro-commit` repetido ou com PR aberto | CT-04 | PR existente | passou |
| Sem as opções, como antes | CT-05 | n/a | passou |
| Texto do autor preservado | CT-06 | linha que imita a marca | falhou; A5 |
| Nenhuma conferência some | CT-07 | suíte do CI | falhou; A1 a A3 |

## Cenários e resultado real

Repositório local com `origin` próprio e `gh` falso que guarda o estado do PR.

- CT-01: o rascunho nasce com `Revisão: ainda não`; depois de outro commit, o `--revisao` troca para `pronto no head <sha>` e a lista de arquivos ganha o novo. As seções do autor seguem iguais.
- CT-02: a ferramenta não percebe sozinha um commit novo. A marca fica com o sha antigo, e só quem compara com o head do PR vê; rodar `--revisao` de novo confere e atualiza.
- CT-03: rc=1 com a linha `mutante:`, sem chamar o `gh`; o corpo não muda. A marca de um head anterior continua lá, com o sha dele.
- CT-04: o `gh pr create` falha, rc=1, e o corpo fica intacto.
- CT-05: mesma chamada `pr create --draft` e corpo sem linha `Revisão:`.
- Texto posto direto no PR: o `--revisao` troca o corpo inteiro pelo das seções passadas, como a ajuda declara.

Testes: `tests.test_abrir_pr_primeiro_commit`, 7 verdes. `forge-mutante --cobertura --base 01d3db6d1c4901a9d2d702d1fcd9833e11b581e0` lista as guardas do diff como cobertas; a prova dos mutantes é o job de mutação do CI, verde.

Vermelho antes do verde:

```
vermelho: base=01d3db6d1c49 head=8c982feae25c módulos=test_abrir_pr_primeiro_commit (restrito por --modulos)
contagem: não prova (passa na base)=1; prova (asserção)=6
```

O que não prova é o de erro de uso com as duas opções juntas, que na base também sai com 2.
