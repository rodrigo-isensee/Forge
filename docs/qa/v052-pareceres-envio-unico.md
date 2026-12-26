---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-pareceres-envio-unico
commit: f85e8acfb793faaafdcaab5f5af4c666e15386ae
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-24
---
# QA: v052, PR 1732 (E900.36)

afrouxamento real: não. `bin/forge_pareceres.py`, `bin/forge-check` e os hooks não mudam. O comando não publica, não grava status e não decide aprovação; só acrescenta recusas antes de um `git push` comum, com o pre-push. A receita muda quem envia, não o que se confere.

- ci: f85e8acfb793faaafdcaab5f5af4c666e15386ae verde

## Achados
- A1 (recomendado) bin/forge-enviar-pareceres:103 · Com o remoto avançado, o envio é recusado e o comando sugerido repete a recusa: a mensagem não manda fazer `git pull --rebase` nem cita a receita.
- A2 (recomendado) bin/forge-enviar-pareceres:75 · Rodar de novo após envio barrado ou interrompido recusa com "o commit não é o head do PR", sem dizer que falta só enviar; o Ctrl-C no envio sai com traceback e sem o comando.
- A3 (recomendado) bin/forge-enviar-pareceres:94 · Ctrl-C ou prazo estourado no `cherry-pick` não desfaz a junção: ficam commits parciais e a operação em curso. Nada se perde; recupera com `git reset --keep <head do PR>`, que a saída não informa.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Junta os três e envia uma vez | suíte do comando e ensaio E1 | 1 envio, 3 commits, autor por papel | passou |
| Recusa não envia e mantém o head | suíte: falta, sem publicação, outro arquivo, outro nome, repetido, protegida | branch local e remota iguais | passou |
| Cada recusa diz o que fazer | ensaios E1, E2, E3, E6 | próximo passo na mensagem | parcial (A1, A2) |
| Parar no meio deixa a cópia utilizável | junção que falha (suíte, E6); interrupção (E4, E5) | cópia recuperável, sem perda | passou com ressalva (A3) |
| Arquivo no índice não se perde | suíte: novo, mudado, `add -N` | índice e arquivo iguais | passou |
| Mudança fora do índice não se perde | suíte e E6 (documento versionado mudado) | conteúdo igual | passou |

## Cenários e resultado real
Ensaio local: três cópias, remoto nu e `gh` falso, sem rede no GitHub.

- E1 · três pareceres válidos: rc=0, 1 envio. Rodar de novo: rc=1, nada muda.
- E2 · pre-push barra: rc=1, 0 envios, três commits na raiz; o comando impresso, rodado depois, envia. Rodar a ferramenta de novo: recusa (A2).
- E3 · remoto avançado: rc=1 (A1); `git pull --rebase` e `git push` resolvem.
- E4 · Ctrl-C na junção, com a parada forçada por um gancho `post-commit` do ensaio: commits parciais (A3). `git cherry-pick --abort` sozinho não voltou ao head; `git reset --keep` no head do PR voltou, e a nova rodada juntou e enviou. A janela sem o gancho é curta.
- E5 · Ctrl-C no envio: três commits na raiz, índice limpo, 0 envios (A2).
- E6 · documento do QA versionado e mudado fora do índice: rc=1, head igual, conteúdo igual; limpo o arquivo, enviou.
- E7 · merge em curso com o índice igual ao head: o comando juntou e enviou, e o merge continuou em curso. É a mesma classe do recomendado de operação em curso já aberto no review; não conto de novo.

## O que conferi
- `tests/test_pareceres_envio_unico.py`: 23 testes, OK.
- Vermelho antes do verde (`forge-testes --vermelho`):

```
vermelho: base=61f53d3f5ad8 head=108cbbdb7a5e módulos=test_pareceres_envio_unico (restrito por --modulos)
revertidos à base: bin/forge-enviar-pareceres, bin/forge-testes, changelog.d/v052-pareceres-envio-unico.md, docs/indice-forge.md, docs/reviews/v052-pareceres-envio-unico.md, docs/security/v052-pareceres-envio-unico.md, skills/briefs-e-conferencia/envio-de-parecer.md
contagem: prova (asserção)=23
```

- Mutação: `forge-mutante --cobertura --base <Base-sha>` lista as guardas mudadas como cobertas (declaradas; a prova é do CI). As três specs do diff estão verdes no CI do head revisado; não rodei mutantes aqui.
- Não verificado: uso num PR real; SIGKILL no meio da junção.
