---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-busca-parcial
commit: c66b9daab66f7e6bb392db9f7a462a13228180df
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049, testes dos ramos de falha da busca antes de perguntar (PR 1663, E1.3389)

PR só de teste: `tests/test_forge_dono.py`, a spec `tests/mutantes/v049-teste-busca-parcial.json` e o fragmento de changelog. Nenhum código de produção muda e nada se afrouxa. Parecer de quem não escreveu o teste.

- ci: c66b9daab66f7e6bb392db9f7a462a13228180df verde

Check-runs do head revisado (run 51114999165 e catraca no run 51114998754): todos concluídos com sucesso; só os jobs de push na develop e a cobertura informativa saem pulados.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Quadro ilegível vira aviso de busca parcial, sem bloquear a pergunta, e o que se leu ainda bloqueia (E1.3372) | `test_quadro_ilegivel_so_avisa_busca_parcial` | `OSError` na leitura do quadro | passou |
| Ordens ilegíveis viram aviso de busca parcial, e o quadro lido ainda bloqueia (E1.3372) | `test_ordens_ilegiveis_so_avisam_busca_parcial` (subTest `OSError`) | `OSError` na leitura das ordens | passou |
| O hook das ordens que não carrega também só avisa (E1.3372) | `test_ordens_ilegiveis_so_avisam_busca_parcial` (subTest `ImportError`) | `import` do hook falha | passou |

## Cenários e resultado real
- Classe tocada, como root (uid 0) e com o ambiente limpo (`env -i`, só `PATH` e `TMPDIR`, sem variável de CI nem `HOME`): `python3 -m unittest -v tests.test_forge_dono.BuscaAntesDePerguntar` deu `Ran 19 tests in 1.524s` e `OK`.
- Independência do ambiente: as falhas são injetadas por `unittest.mock`, não por permissão de arquivo, então valem como root. A raiz temporária não tem `.git`, e nela `hooks/ordens.py:41` não lê ordem nenhuma da máquina.
- Cada teste compara a lista inteira de avisos e exige que o bloqueio continue com o que foi lido.

## Mutação
- O job `mutação (specs do diff) (tests/mutantes/v049-teste-busca-parcial.json)` do head revisado (id 157867330247) concluiu com sucesso. Ele roda `bin/forge-mutante` na spec, que só sai com 0 quando todos os mutantes morrem (ou são equivalentes declarados, e a spec não declara nenhum) e algum teste rodou. Daí que os três mutantes da spec morreram: o do quadro e os dois das ordens, em `bin/forge_dono.py`.
- Limite da prova: o resultado vem do código de saída do job; as linhas por mutante do log não foram lidas, porque o download do log foi negado nesta sessão.
- Sem mutação local, por causa da carga da máquina (instrução do brief). Nenhuma linha de guarda mudou no diff, então não falta mutante.
- `forge-testes --vermelho` não se aplica: o comportamento testado já existe na base; quem prova que o teste cai sem o ramo é a mutação.

## Plano (bordas, permissões, acessibilidade)
Não há especificação de UX, contrato de API nem tela: acessibilidade e E2E não se aplicam. A suíte inteira não foi rodada aqui; vale a do CI no mesmo sha.
