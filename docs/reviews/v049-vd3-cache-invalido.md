---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-cache-invalido
commit: bfd7d9273d463044109eddf3c2406e2e3ac84a6b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049 (PR 1670, cache inválido na VD-3)

Etapa E1.3431, sobre a entrega E1.3430. Base `develop` em c304887d06ba6010169b8d7e656938f5633d3d88; head revisado bfd7d9273d463044109eddf3c2406e2e3ac84a6b (2 commits, 9 arquivos).

## Achados
- A1 (recomendado) bin/forge-check:2929 · Se `<P>` é worktree de outro repositório e o git dela não se lê, a prova que está só na cópia principal some sem aviso; a develop avisava, a 0.50.4 já calava. Nenhum bloqueio se perde. Cartão: avisar que a cópia principal de `<P>` não foi lida.
- A2 (recomendado) changelog.d/v049-vd3-cache-invalido.md:2 · Nem o fragmento nem o corpo do PR dizem que, com marcador ou git ilegível e sem prova nos caches lidos, o aviso `versão não conferida` some. A tabela do PR não tem a linha "aviso vira silêncio".

## Parecer
Aprovado. **Afrouxamento real: não.** Nenhum bloqueio da 0.50.4 ou da develop se perde na medição abaixo. O que some, em arranjos de leitura quebrada, é um aviso, que nunca parou nada.

**Medição.** Sonda minha, sem a grade do autor: `avaliar_versao` (`cmd=pr`), `e_o_forge` e `autorias` da 0.50.4, da develop e do head. Roda de 4 pastas (`<P>`, clone e worktree em `.forge/wt`, repositório de dentro), com 6 conteúdos de cache em `<P>` e na pasta, marcador bom, ilegível ou ausente em cada uma, git de `<P>` legível ou fora do UTF-8, `<P>` cópia principal ou worktree, manifesto do Forge ou não. São 10080 casos, no Python 3.12.16 e no 3.14.4 de verdade.

| Head contra | 0.50.4, 3.12 | 0.50.4, 3.14 | develop, 3.12 | develop, 3.14 |
|---|---|---|---|---|
| perde o bloqueio | 0 | 0 | 0 | 0 |
| aviso vira bloqueio | 1670 | 609 | 2110 | 1147 |
| erro interno vira bloqueio | 162 | 212 | 163 | 264 |
| erro interno vira aviso | 636 | 784 | 647 | 1142 |
| aviso vira silêncio | 1483 | 338 | 1818 | 708 |

As contagens medem combinações da grade, não frequência de uso.

**1. `copias_de_estado` com o git de `<P>` ilegível.** Nenhum chamador passa a aprovar por um caminho novo. Os chamadores são três: `e_o_forge`, `comparar_com_o_cache_do_projeto` e `autorias`.
- Uma segunda sonda comparou, no clone, o git de `<P>` ilegível com o git de `<P>` que apenas falha: 1464 casos, resultado idêntico no head nos três, nos dois Pythons. A develop já trata assim o git que falha; no 3.12, a única diferença dela é o erro do marcador ilegível, do item 2.
- Autoria: onde a develop saía com erro, o head lê o registro de `<P>`, a pasta onde o hook grava, à frente do registro do clone. `autorias_do_publicar` não usa essa lista para escolher o registro.
- `e_o_forge`: o erro vira `False` quando há marcador ou prova do doutor. Só vira `True` com o manifesto do Forge e nenhum dos dois, como com o git legível.
- Custo: A1. O git da própria `raiz`, na primeira linha da função, segue levantando erro, que vira aviso.

**2. `os.path.isfile` no lugar de `Path.is_file`.**
- No 3.14, a troca não muda nada: com o git legível, nenhum aviso vira silêncio contra a develop.
- No 3.12, o veredito muda contra a 0.50.4, e passa a ser o do 3.14 e o do marcador apagado. Com prova num cache que a função lê, o aviso vira bloqueio. Sem prova nos caches lidos, o aviso do erro de leitura vira silêncio (A2). Exemplo: no repositório de dentro, com o marcador de `<P>` ilegível, o atraso de `<P>` não é procurado, igual ao marcador apagado.
- `e_o_forge` com marcador ilegível, manifesto do Forge e sem prova do doutor dá `True` no 3.12, onde levantava erro. Quem apaga o marcador já obtinha isso na 0.50.4; não é caminho novo.

**3. Os dois `except Exception`.** São adequados. Os erros provados são de famílias diferentes (`ValueError`, `RecursionError`, `MemoryError`, `OSError`); listar tipos repetiria o defeito no próximo. `KeyboardInterrupt` e `SystemExit` seguem subindo.
- Em `comparar_com_o_cache_do_projeto`, o erro vira `erro` daquele cache: nunca `ok` nem silêncio. O `try` cobre só a leitura de um cache.
- Em `cache_vazio`, o erro vira "não é vazio", o lado que mantém a pasta como projeto.

**4. Textos.** As docstrings dizem o que o código faz. O corpo do PR declara as quatro mudanças de código, a leitura de autoria e o JSON aninhado demais sozinho. Conferi este pela linha de comando: `RecursionError` na 0.50.4 e na develop; no head, o aviso `versão não conferida`, e a conferência segue, o mesmo que as três versões já fazem com um cache de lixo. Falta só o que está em A2.

**Testes e mutantes.** `python3 -m unittest tests.test_vd3_sem_marca`: 62 testes, OK no 3.12.16 e no 3.14.4. `forge-mutante --conferir` acha cada trecho no lugar. A mutação das seis specs do diff está verde no CI. A troca do mutante do cache ilegível, em `tests/mutantes/v049-vd3-repo-aninhado.json`, é correta: as duas guardas barram o mesmo erro de leitura, e tirar só uma não muda o comportamento.

**Tamanho.** 17 linhas a mais e 8 a menos em `bin/forge-check`, um comportamento.

**Limite da prova.** O prazo vencido do git e a falta de memória foram conferidos só pelos testes do autor, com erro simulado; a minha sonda usou a saída fora do UTF-8.

- ci: bfd7d9273d463044109eddf3c2406e2e3ac84a6b verde
Lido em `gh pr checks 1670` (run 51261867590): suíte 3.12 partes 1 a 10, teto de pulados, instalação, verificações longas e mutação em pass. Fora do verde, só `bateria (espera parecer)` e a `catraca`, que espera o rótulo; a `catraca (conferência)` passou.
