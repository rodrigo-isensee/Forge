---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-pura
commit: 21a3eab95f3487131edb67773c727d0ef32b1219
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (E1.1052, PR 1338, PR-1 do desenho catraca-aprovado-forjado)

Gatilhos: catraca (arquivo protegido `tests/catraca.py`), autoria de parecer, conferência de entrada da API do GitHub (dormente).

## Resumo
Delta lido (base af1a0657, head 21a3eab9): `tests/catraca.py` (+36, só `conferir_publicacao` em 2452-2485), `tests/test_catraca_autoria.py` (novo, 25 testes), três specs de mutantes e o fragmento do changelog. `_pareceres_e_espera` (2540) e `LINHA_DE_ESPERA` (160) não mudam; a função não tem chamador, então nada muda no CI até o PR-4. Os commits depois do head (3be0f0ca, be87cc1e) só trazem os pareceres de QA e review.

Fecho de A1 a A7 do desenho e de CA1/CA2 da Emenda CA (ADR 0019), pela leitura de `tests/catraca.py`:
- CA1, M1.2 (filtro pela conta antes do mais novo): 2466-2467 filtram contexto e `creator` dentro do `sorted`; o mais novo é `dela[-1]`, ordenado por `(created_at, id)` (`fp.quando`). Teste `test_a5_filtro_pela_conta_antes_de_escolher_o_mais_novo`.
- A1: sem status da dona, `falta` (2470-2471); com status de outro texto, sha256 da descrição diferente do arquivo (2479). Testes `test_a1_*`.
- A2: `commit:` fora dos commits do PR (2468), PR do `target_url` (2474), `html_url` do comentário igual ao do status (2477), `branch:` igual ao ramo e `commit:` igual ao commit do status (2481). Testes `test_a2_*`.
- A3: contexto pela lista fechada `CONTEXTOS[tipo]` (2463) e `tipo:` do arquivo igual ao tipo da pasta (2481); status de outro contexto não entra no filtro e dá `falta`. Testes `test_a3_*`.
- A4: a função não recebe autor nem committer. Teste `test_a4_autor_do_commit_nao_prova_autoria`.
- A5: `creator` do status (2467) e `user` do comentário (2477) iguais à dona, em minúsculas dos dois lados. Testes `test_a5_*`.
- A6: sha256 da descrição = corpo do comentário relido = texto do arquivo, normalizados (2479). Testes `test_a6_*`.
- A7: vale o mais novo entre todos os commits do PR; `state` e veredito da descrição precisam ser `success` (2474). Testes `test_a7_*`.
- CA2: forma errada levanta `ValueError` (2484-2485) antes de qualquer `return`, porque o `sorted` lê todos os statuses dos commits do PR primeiro. A8 fica com o PR-2 e o PR-4, como o desenho diz.

Decisão do autor (CA2): status de outro contexto ou de outra conta dá `falta` (espera), não `diverge`. Está conforme o CA2 ("sem status da dona no contexto: espera") e nunca dá verde.

Recomendado do review (`tests/catraca.py:2476` e `:2479`: `id` do comentário que não é inteiro ou `body` que não é texto dá `diverge`, não `ValueError`): não explorável. As sondas abaixo mostram que nenhum desses tipos chega a `vale` com texto diferente: `body` None, int, lista, dict, bool ou bytes dá `diverge`, porque `str()` desses tipos nunca começa com `---` e o sha256 não bate com o texto do arquivo, que tem frontmatter. `id` 7.0 ou True só dá `vale` quando status, URL, conta, sha256 e frontmatter já batem com o comentário legítimo da dona, o mesmo veredito da forma certa. Os dois desfechos dão rc 1 no PR-4 (CA2); muda só a mensagem ("defeito" ou "rode de novo"). E o JSON tem só duas origens: o passo do workflow do PR-2, que grava os tipos da API (id inteiro, body texto ou nulo), ou um workflow editado na branch. Nesse segundo caso o atacante forja o JSON inteiro, com ou sem confusão de tipo, e quem barra a edição é a catraca `regras` (rótulo do dono em `.github/workflows/`). Não promovo a bloqueante.

Contrato para o PR-2 e o PR-4 (sem achado neste PR): (1) `commits` tem que ser a lista de commits do PR lida da API: a barreira "fora da base efetiva" do A2 depende disso (2468); (2) `riscos-aceitos` dá `vale` sem conferir o aceite, que segue na leitura do arquivo atual e precisa seguir em vigor quando o PR-4 ligar a função; (3) o `ValueError` vira rc 1 com "rode de novo" no chamador (CA2).

Suíte: CI todo verde no be87cc1e (run 48155740181, a árvore de código igual à do 21a3eab9; só os dois pareceres mudam): bateria (pareceres, passos, python 3.14, verificações longas, suíte verde), catraca (conferência), instalação, suíte 1/10 a 10/10, teto de pulados, árvore já provada. Em espera, como previsto, ficam só `bateria (espera parecer)` e `catraca (espera rótulo)` (o rótulo do dono pelo arquivo protegido). Rodado aqui com `FORGE_SUITE_PROCS=1`: `tests.test_catraca_autoria`, 25 OK.

## Detalhe dos achados
Sem achado de segurança. Sondas, executadas com `python3 -I` sobre os ajudantes do próprio `tests/test_catraca_autoria.py` (sem rede): legítimo dá `vale`; `body` None, int, lista, dict, bool e bytes dão `diverge`; `id` "7" dá `diverge`; `id` 7.0 dá `vale`, e True com URL `#issuecomment-1` também (é o mesmo comentário legítimo); empate de `created_at` com aprovado de id maior dá `vale`, e com reprovado de id maior dá `diverge` (desempate por id); login da dona em outra caixa dá `vale`; `commit:` abreviado dá `diverge`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, `git diff`, `gh pr checks` e `gh run view`, o módulo de teste novo e as sondas. O delta não tem segredo (só código de teste e fixtures sintéticas). gitleaks e zizmor não se aplicam: o delta não tem workflow nem credencial.
