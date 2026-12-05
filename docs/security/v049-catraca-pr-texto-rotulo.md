---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-pr-texto-rotulo
commit: 1d0e1b1e24ad360627ea62e56d54fe15cba7928a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1263, E1.598)

Escopo: `tests/catraca.py` (`rotulos_do_evento`, `violacoes_do_rotulo_declarado`, fiação em `_main`), `tests/test_catraca.py` (classe `RotuloDeclaradoNoTextoDoPr`, 9 testes), `tests/mutantes/v049-catraca-pr-texto-rotulo.json` (8 mutantes, um por guarda) e o fragmento do changelog, de `ce25daf5` a `1d0e1b1e`. Os commits por cima (`ae3033b8`, `0bdce6b6`) só trazem os pareceres de review e QA.

## Gatilhos
Gatilhos: controle do Forge (catraca, arquivo protegido `tests/catraca.py`; R-CONFORMIDADE).

- ci: 1d0e1b1e24ad360627ea62e56d54fe15cba7928a verde
- Check-runs do próprio `1d0e1b1e`: suíte 1/10 a 10/10, baterias (pareceres, passos, 3.14, verificações longas), instalação, teto de pulados e `catraca (conferência)` em success; o `catraca` sai como `catraca (conferência verde, falta rótulo)`, a espera esperada. Rodei só a classe nova (9 testes, OK), sem suíte nem mutação local.

## Conferência
- Só aperta: a função nova só soma violação ao modo `pr-texto` (`tests/catraca.py:2630`); nenhum caminho que reprovava na base passa a passar. O passo de regras (`.github/workflows/catraca.yml:51-71`, inalterado) segue sendo a trava do rótulo, com o dono e o instante conferidos; o `pr-texto` aceitar o rótulo de qualquer autor (`:2286`) não abre nada, porque sem o rótulo válido o regras dá espera e o check exigido `catraca` não fica verde no nome exato.
- Entrada forjada: o corpo do PR entra por env (`catraca.yml:77`), sem interpolação em shell; o regex da linha (`:2276`) é ancorado e sem retrocesso catastrófico; o `<!--.*?-->` é o mesmo de `:1882` e `:2186`. O CI roda a catraca da base (`catraca.yml:60-63,78`): o PR não confere a si mesmo com o código novo.
- Leitura que falha: evento ilegível, JSON fundo demais (`json_raso`), sem `pull_request`, `labels` nulo, rótulo sem `name` ou com `name` não hasheável caem no `except` de `:2268` e contam como nenhum rótulo (falha fechada; `test_evento_ilegivel_ou_sem_o_pr_barra` e as guardas `:2267-2268` na spec de mutantes). Erro do git em `regra_protegidos` levanta e deixa o passo vermelho (falha fechada).
- Estado do GitHub mentindo: os rótulos vêm do payload do evento (`$GITHUB_EVENT_PATH`, gravado pelo runner, fora do alcance do PR). Reexecução de rodada velha usa o payload velho: sem o rótulo, reprova (fechado); com um rótulo depois removido, o `pr-texto` passa, mas o regras lê o estado atual pela API e segura. `$GITHUB_EVENT_PATH` ausente só ocorre fora do Actions (`:2283`, só aviso; `test_fora_do_actions_avisa_e_nao_barra` e as guardas `:2263` e `:2283` na spec).
- Ataques do corpo do PR, um a um, com o teste: 1 `test_catraca_yml_com_a_linha_e_sem_rotulo_barra` e `test_modo_pr_texto_reprova_o_ataque_e_passa_com_o_rotulo` (guarda `:2286`); 2 `test_com_o_rotulo_passa_e_outro_nome_nao_vale` (comparação exata com `ROTULO`); 3 `test_evento_ilegivel_ou_sem_o_pr_barra`; 4 `test_variacao_de_caixa_e_acento_conta`; 5 `test_pr_sem_arquivo_protegido_passa` (guarda `:2280`); 6 `test_sem_a_linha_ou_com_ela_em_comentario_passa` (guarda `:2277`); 7 `test_arquivo_do_dia_a_dia_fica_com_o_parecer` (guarda `:2279`); 8 `test_fora_do_actions_avisa_e_nao_barra`. Todos rodados aqui, OK.
- A1 e A2 do review e do QA (vermelho em vez de espera, entrega travada) são de fluxo, não de segurança; não abrem caminho de contorno. A correção que vier (espera rc 3 ou o qualificador do modelo) precisa manter a leitura do evento falha fechada e o passo de regras como a trava; volto a conferir no delta.

## Achados
- A1 (recomendado) tests/catraca.py:2276 · não explorável: a trava é o passo de regras. A linha escapa com grafia que a tela mostra igual: item de lista (`- Rótulo:`), negrito (`**Rótulo:**`), citação (`>`), acento decomposto (NFD) ou caractere invisível no início; o corpo volta a contradizer o check sem aviso.

## Sondas

## Detalhe dos achados
A1 · evidência `tests/catraca.py:2276-2277`; sonda local do regex (sem o comentário removido): casam `Rótulo: sem afrouxamento real (catraca)`, caixa alta, `Rótulo:sem`, espaço não separável; não casam `- Rótulo: sem afrouxamento`, `**Rótulo:** sem afrouxamento`, `> Rótulo: …`, `Ro` + U+0301 `tulo: …`, U+200B no início e dois-pontos de largura total. Caminho de ataque: o autor de um PR que muda arquivo protegido escreve a declaração numa dessas grafias; a conferência nova não dispara e o PR volta ao comportamento da base (espera do regras, rótulo do dono exigido). Ganho: só o texto enganoso ao dono, que a ideia queria pegar; nenhuma trava contornada. Severidade baixa. Correção mínima: normalizar o corpo (NFC, remover U+200B a U+200D e U+FEFF) e aceitar prefixo de marcação no início da linha (`^[\s>*_\-+]*R[óo]tulo[*_]*\s*:`), com um caso no teste 4 para cada grafia. Esforço P. Dono: autor do PR (tech-lead da branch).

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura estática, a classe nova de testes e uma sonda local do regex; nenhuma varredura de segredos ou dependências se aplica (sem dependência nova nem segredo no diff).
