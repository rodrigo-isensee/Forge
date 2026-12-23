---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-repo-aninhado
commit: ea38145f60e41e61e61de871b1b49d87c5880f8e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1668, VD-3 no repositório de dentro)

Escopo: o delta da volta 1, de `3fb28763` (o último código revisado) a `ea38145f`, em `bin/forge-check`. De `67aa9d5c` a `3fb28763`, vale a 1.ª rodada (resumo no fim).

**Afrouxamento real: não.** Nas sondas, este head não perde nenhum bloqueio que a 0.50.4 ou a develop (`67aa9d5c`) dão. O afrouxamento da 1.ª entrega (A1) está fechado.

## Gatilhos
Gatilhos: guarda de versão VD-3.

## Sondas
- S1 · avaliar_versao(cmd=pr) em P, com marcador e atraso provado; `.forge` da pasta acima de P é link para um nome de 300 letras; `is_file` com a regra da versão do CI · espera: bloqueio (0.50.4 e develop) · obtido: bloqueio (na 1.ª entrega, aviso)
- S2 · o mesmo arranjo de S1, rodado no repositório git sem marcador dentro de P · espera: bloqueio (0.50.4) · obtido: bloqueio (na 1.ª entrega, aviso)

## Detalhe dos achados
**A1 (bloqueante da 1.ª rodada): fechado.** `bin/forge-check:13622` para no primeiro marcador, a correção pedida. Teste: `ErroDeLeitura.test_forge_ilegivel_acima_do_projeto`, com S1 e S2 literais; o mutante que volta à lista com o corte morre no CI.

**As duas trocas por `arquivo_existe` fazem parte do conserto.** Elas fecham a mesma família do A1: o erro de leitura num lugar descartava a prova de atraso achada em outro.
- `ler_o_cache` (`bin/forge-check:13633`): o cache que não se lê vira `erro` só dele, e o mais grave decide. Nunca vira `ok`. Sem a troca, um cache ilegível no repositório de dentro, no clone ou na worktree rebaixava o bloqueio a aviso.
- `copias_de_estado` (`bin/forge-check:2925`): o marcador ilegível do projeto conta como ausente. Com cache no projeto, ele segue lido, porque a outra metade da condição não mudou.
- Efeito fora da VD-3: `copias_de_estado` também serve a `autorias` e a `e_o_forge`. Com o marcador do projeto ilegível e sem cache nele, `autorias` levantava erro e passa a ler o registro do próprio clone. É o que a 0.50.4 lê sempre, e o que a develop já faz com o marcador ausente. Quem consegue tornar o marcador ilegível também consegue apagá-lo, então não ganha nada novo. `e_o_forge` levantava o mesmo erro. Agora, com marcador na própria cópia, responde que não é o Forge, e a comparação segue (o lado estrito); na worktree posta fora do projeto, sem marcador e com manifesto do Forge, responde que é, como na 0.50.4, e o `pr` avisa antes e depois da troca.

**Formas vizinhas.** 1372 casos: nome longo, laço de links e permissão negada (no próprio alvo e na pasta dele), em 12 lugares (`.forge` acima do projeto; marcador, cache e `.forge/run` do projeto; pasta do meio; marcador e cache do repositório de dentro, do clone e da worktree), rodando de 5 pontos, com e sem cache próprio e com a verificação ligada e desligada.

| Comparação com este head | bloqueio perdido | bloqueio ganho |
|---|---|---|
| 0.50.4 | 0 | 468 |
| develop `67aa9d5c` | 0 | 216 |
| 1.ª entrega `3fb28763` | 0 | 102 |

- Seguem em aviso, como na 0.50.4: marcador do projeto ilegível (nome longo ou pasta sem acesso), visto do próprio projeto ou do repositório de dentro; `.forge` ilegível entre o ponto de execução e o projeto; o único cache existente ilegível por nome longo ou leitura negada.
- Uma diferença sem perda de bloqueio, em 15 casos: com `.forge/run` do projeto inacessível, a 0.50.4 avisava e este head segue calado. Já é assim na develop, desde o PR 1641; não vem deste PR (cartão abaixo).
- Com a regra nativa de `is_file` da estação, os mesmos 1372 casos não têm perda nenhuma.
- Limites da prova: a regra da versão do CI foi emulada, como na 1.ª rodada; a permissão negada foi simulada nas chamadas de leitura, porque o processo roda como root. A suíte do CI roda na versão real.

## Medido na 1.ª rodada e ainda válido
- Marcador falso (arquivo ou link para arquivo) no repositório de dentro, ou entre ele e o projeto, esconde o cache do projeto e cala a guarda. É igual na 0.50.4 e na develop.
- Marcador que é pasta, link quebrado ou link para pasta não esconde: bloqueia, como na 0.50.4.
- Cache em dia plantado no repositório de dentro sem marcador não vira `ok`; vale o mais grave. Junto de um marcador falso no meio, cala, como na 0.50.4.
- Plantar marcador no repositório de dentro solta o `pr` só ali, como na 0.50.4. Na raiz do projeto, plantar ou tirar marcador não solta.
- Grade de 46656 combinações de marcador, cache e ponto de execução: nenhuma perda contra a 0.50.4 nem contra a develop. Ela rodou na 1.ª entrega e não foi repetida; o delta só muda o resultado quando há erro de leitura.

## Plano em cartões
- Marcador falso no repositório de dentro (média, `forge:tech-lead`, esforço P): anterior a este PR. Somar os caches de todas as pastas marcadas acima, com o erro de leitura tratado por pasta, para não reabrir o A1.
- Worktree do repositório de dentro posta fora do projeto (baixa, `forge:tech-lead`, esforço P): segue calada nas três versões.
- `.forge/run` do projeto inacessível (baixa, `forge:tech-lead`, esforço P): `comparar_com_o_cache_do_projeto` usa `lexists`, que trata a falta de acesso como ausência; voltar a avisar, como na 0.50.4.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `ea38145f`: suíte (10 partes), instalação e mutação verdes; pendentes só os checks que esperam parecer ou rótulo. Rodados aqui: `tests.test_vd3_sem_marca` (53, OK) e as sondas, em pasta temporária. `gitleaks` não rodou: o diff não toca segredo nem configuração.
