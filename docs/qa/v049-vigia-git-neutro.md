---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vigia-git-neutro
commit: d42c2379e7d42af8d83351b94f10926c7060836c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-24
---
# QA: v049, leitura do git pelo vigia (PR 1726, E1.3835)

Aprovado. Num projeto sem repositório aninhado, o vigia avisa o que mudou como antes; as diferenças são as do link, que passa a contar pelo destino.

afrouxamento real: sim. O `vigia` é um hook de controle e, dentro de repositório aninhado registrado no índice, deixa de dar avisos que dava. Nenhum bloqueio muda. O corpo do PR diz isso em seção própria, com a lista do que fica sem aviso, e o texto é fiel ao que o código faz.

- ci: d42c2379e7d42af8d83351b94f10926c7060836c verde

## Achados
- A1 (recomendado) changelog.d/v049-vigia-git-neutro.md:2 · a lista do que fica sem aviso omite o commit novo num aninhado dentro de outro, sem arquivo mudado, e diz que commit novo segue acusado; o corpo do PR já traz a exceção. Somar ao fragmento.
- A2 (recomendado) docs/hooks.md:96 · a lista do que o `vigia` não detecta não cita as perdas deste PR; o corpo do PR registra a pendência.
- A3 (recomendado) hooks/vigia.py:494 · projeto com `ignore = all` num submódulo em pasta vigiada passa a receber a linha `git` do commit novo, que antes não saía; é aviso a mais, não dito no corpo do PR.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3835: arquivo comum segue acusado | `test_arquivo_comum_pendente_segue_acusado` e sonda | alterado, criado, apagado, permissão, índice | passou |
| E1.3835: link trocado segue acusado | `test_link_do_aninhado_segue_acusado` e sonda fora do aninhado | link trocado; arquivo trocado por link de igual conteúdo | passou |
| E1.3835: link quebrado segue acusado | `test_link_do_aninhado_segue_acusado` e sonda fora do aninhado | link sem destino | passou |
| E1.3835: commit novo no aninhado segue acusado | `test_commit_novo_no_aninhado_segue_acusado` | primeiro nível de aninhamento | passou |
| Perdas ditas no corpo do PR | sonda base contra head | solto na abertura, aninhado de segundo nível | passou (A1 no fragmento) |

## Cenários e resultado real
Sonda descartável: o mesmo cenário com o `vigia` da base (`66bf0d2`) e o do head, em repositório de brinquedo.

| Cenário | Base contra head |
|---|---|
| Arquivo comum alterado, criado, apagado, só permissão, só índice | igual |
| Link parado; arquivo novo fora do índice; repositório aninhado não registrado | igual |
| Aninhado: commit com arquivo mudado; pasta apagada; só o `.git` dele apagado | igual |
| Aninhado: arquivo apagado | o head diz só `em-vigor` (a base repetia com a linha `git`) |
| Aninhado: solto antes da abertura; commit em aninhado de segundo nível | o head cala (declarado no corpo do PR) |
| Link trocado em pasta comum | o head diz `em-vigor` para os dois casos (arquivo trocado por link, link que passa a quebrado) |
| Link novo para pasta, ignorado pelo git | o head avisa, a base calava |
| Submódulo com `ignore = all` e commit novo | o head avisa, a base calava (A3) |
| Ponto de partida gravado pela base, `Stop` do head | link de pasta e link quebrado já existentes saem uma vez como `criado` (declarado) |

Os limites de 2 MB e de 3.000 arquivos, as pastas não percorridas e o link conferi pelo código (`hooks/vigia.py`, `arquivos_em_vigor` e `hashes`); o de 2 MB tem também teste.

## Vermelho antes do verde
`bin/forge-testes --vermelho 66bf0d2740f241466198596926313ef2b2534621 --modulos test_vigia_git_neutro` (saída 0):

```
vermelho: base=66bf0d2740f2 head=016b300a7efc módulos=test_vigia_git_neutro (restrito por --modulos)
revertidos à base: changelog.d/v049-vigia-git-neutro.md, docs/reviews/v049-vigia-git-neutro.md, docs/security/v049-vigia-git-neutro.md, hooks/vigia.py
mantidos no HEAD: tests/mutantes/v049-vigia-git-neutro.json, tests/test_vigia_git_neutro.py
contagem: não prova (passa na base)=4; prova (asserção)=5
```

Os 4 que passam na base são controle ou guardam o que não podia mudar (arquivo comum, arquivo ignorado, commit novo, montagem da isca). O head `016b300` só soma a `d42c237` dois pareceres em `docs/`.

## Testes e mutação
- Rodados aqui: `tests.test_vigia_git_neutro`, `tests.test_hook_vigia` e `tests.test_forge_vigia`, 60 testes, OK.
- Mutação: não rodada à mão (só no CI neste pedido). O check `mutação (specs do diff) (tests/mutantes/v049-vigia-git-neutro.json)` está verde. Conferi a spec contra o diff: cada guarda mudada em `hooks/vigia.py` tem mutante declarado.
- Suíte completa: só no CI. Interface e acessibilidade: não se aplicam (hook).
