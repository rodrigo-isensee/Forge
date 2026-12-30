---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promover-git-limpo
commit: 41d82c314b2b72520a90c25b46445752a99707b2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-29
---
# QA: v052, etapa E900.965 (PR 1987)

Aprovado. A promoção honesta, o ensaio e a conferência de referência dão a mesma saída e o mesmo código na develop e no head; a cópia parcial para antes de qualquer passo.

- ci: 41d82c314b2b72520a90c25b46445752a99707b2 verde

afrouxamento real: não. A leitura passa pelo git das outras ferramentas, com ambiente mais restrito, e a recusa da cópia parcial só acrescenta uma parada. Os códigos de saída comparados não mudaram.

## Achados
- A1 (recomendado) scripts/promover-homolog.py:97 · quando o git falha, a mensagem não traz mais a causa que o git deu (na develop a busca mostrava o erro dele); a mensagem nova pede para conferir rede, credencial e configuração.
- A2 (recomendado) scripts/promover-homolog.py:91 · a busca não usa mais GIT_SSH_COMMAND exportado no ambiente (develop usa, head não), como nas outras ferramentas; nem a mensagem de falha nem o changelog avisam.
- A3 (recomendado) scripts/promover-homolog.py:79 · o script passa a depender do bin/forge-check vizinho; avaliar incluí-lo onde o forge-fechar confere os bytes do auxiliar.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| mesma saída e mesmo código na promoção honesta | CT-01 | checks verdes, pendentes, vermelho, ausentes, catraca vermelha | passou |
| mesma saída no ensaio e na conferência de referência | CT-02 | sha curto ou inexistente, par fora do fluxo, parecer reprovado | passou |
| cópia parcial recusada antes de qualquer passo, nada gravado | CT-03 | três filtros, três modos, chave por include e por worktree | passou |
| caminho de volta | CT-04 | clone completo do mesmo remoto | passou |
| a busca usa a rede do usuário, não a da cópia | CT-05 | core.sshCommand na cópia, no include e no global | passou |
| programas apontados pela cópia | CT-06 | gancho e fsmonitor | passou |

## Cenários e resultado real
Repositório descartável, remoto local e `gh` falso; develop (2f3d3289) e head lado a lado. Nenhuma promoção de verdade.

- CT-01: release e sem release, com e sem `-I`: saída e código iguais (0, 1, 3 e 4).
- CT-02: ensaio, `--conferir-ref` com e sem `--homolog`, enxerto, clone raso, commit-graph (inclusive de alternate), `git replace`, CRLF, só CR, acento no nome e arquivo fora do UTF-8: código igual. As únicas diferenças de texto são o sha no aviso de cópia vigente e os caminhos e linhas no traceback do caso fora do UTF-8, que já existia na develop.
- CT-03: `blob:none`, `tree:0` e `blob:limit=1k`; promoção, `--dry-run` e `--conferir-ref`: código 1, stdout vazio, nenhuma chamada ao `gh` e nenhum arquivo da cópia alterado (`.git` incluído). Worktree de cópia parcial também recusa.
- CT-04: a mensagem manda usar um clone sem `--filter`; no clone completo o ensaio sai com 0.
- CT-05 (ssh sondado): `core.sshCommand` da cópia roda na develop e não roda no head; o de `~/.gitconfig` segue valendo no head.
- CT-06: na develop o programa da cópia roda; no head não roda.
- Tempo do `--conferir-ref` no repositório descartável: 0,16 s na develop e 0,21 s no head (prazo do chamador: 30 s).

## Vermelho antes do verde
```
vermelho: base=2f3d3289cb98 head=41d82c314b2b módulos=test_promover_git_limpo (restrito por --modulos)
revertidos à base: changelog.d/v052-promover-git-limpo.md, scripts/promover-homolog.py
GitQueNaoRoda.test_acima_do_limite_para_com_o_limite_da_promocao · H=ok · B=erro · prova (API ausente)
GitQueNaoRoda.test_forge_check_ausente_para · H=ok · B=falha · prova (asserção)
MesmoGit.test_busca_que_falha_para_com_o_comando_e_a_correcao · H=ok · B=falha · prova (asserção)
MesmoGit.test_busca_usa_a_rede_do_usuario_com_a_mesma_saida · H=ok · B=falha · prova (asserção)
MesmoGit.test_cada_chave_de_copia_parcial_basta · H=ok · B=falha · prova (asserção)
MesmoGit.test_copia_parcial_e_recusada_sem_buscar_objeto · H=ok · B=falha · prova (asserção)
MesmoGit.test_leitura_em_texto_e_crua · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (API ausente)=1; prova (asserção)=5
```
O último guarda comportamento que já existia (fim de linha e UTF-8). Rodada como root.

## Suíte e mutação
- `tests.test_promover_git_limpo` local: 7 testes, OK.
- Suíte e mutação são as do CI no head: partes 1 a 10 e as quatro specs do diff em `pass`; só `bateria (espera parecer)` pendente. O placar não foi lido no log (o destino não está liberado); vale o check.
- `forge-mutante --cobertura --base 2f3d3289`: as duas condições novas com `and`/`or`/`any` cobertas e duas linhas removidas isentas, com motivo.
- Saíram da spec `v052-promocao-script-recusa-2` dois mutantes de linhas que deixaram de existir; os testes deles seguem na suíte do CI.
