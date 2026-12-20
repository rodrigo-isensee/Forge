---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pronto-espera-rotulo
commit: ecad8fd06a7ccf1d5e257f0ecc18ae06797867ef
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (E1.3031, PR 1612, CI-PRONTO-ESPERA-ROTULO)

Escopo: diff `9fc80bf2..ecad8fd0` (bin/forge_pronto.py, tests/test_forge_pronto.py, a spec nova de mutantes do pedido e 5 mutantes realinhados em `tests/mutantes/v0481-d2-resto*.json`, fragmento). 1.ª rodada.

- ci: ecad8fd06a7ccf1d5e257f0ecc18ae06797867ef verde

CI do head lido nos check-runs do sha: suíte 1 a 10, bateria (passos, pareceres, verificações longas, python 3.14, suíte verde falta parecer), instalação, teto de pulados, catraca e catraca (conferência), mutação (lista das specs e as 4 specs do diff), todos success.

## Gatilhos
Gatilhos: controle do Forge (portão de entrega do autor `forge-check pronto`), espera do rótulo afrouxa-regra (R-CONFORMIDADE).

## Achados
- A1 (recomendado) bin/forge_pronto.py:97 · não explorável: a espera decide só pelo rc 3 do passo testes; um rc 3 do executor sem a catraca (teste que encerra o processo com código 3) sai como espera e não como reprovado. O pronto nunca sai 0 nesse caso. Endurecer: exigir a linha `forge-testes: espera:` na saída.

## Sondas

## Detalhe dos achados
**Afrouxamento: não há.** A pergunta do brief foi se a espera deixa passar reprovação real. Não deixa:

- A espera sai 3 e nunca 0 (bin/forge_pronto.py:118); reprovada e não verificável vencem a espera, nessa ordem. Só o passo `testes` com rc 3 vira espera (bin/forge_pronto.py:97); outro passo com rc 3 e o `testes` com rc 1 seguem reprovados (testes `test_outro_passo_que_sai_3_segue_reprovando`, `test_testes_que_saem_1_seguem_reprovando`, `test_reprovada_e_nao_verificavel_vencem_a_espera`).
- Nenhum consumidor trata 3 como verde. O único chamador é `cmd_pronto` (bin/forge-check:1351), que repassa o rc. A prova de entrega exige `rc=0` na última linha do log do pronto (bin/forge-check:4714). O CI roda a suíte inteira e a catraca à parte, sem ler o pronto.
- O rc 3 do `forge-testes --afetados` vem de `desfecho` (bin/forge-testes:914): só com testes verdes, e só com a catraca em 3 ou em 1 com todas as violações liberáveis pelo rótulo (sem R-CUSTO e sem a marca de não liberável). Teste vermelho com catraca dá 1 (bin/forge-testes:909-910). Essa regra é anterior ao PR, que só a lê.
- A1, a sonda local (nenhum bloqueante, por isso fora do bloco `## Sondas`): `conferir` com o passo `testes` = processo que encerra com `os._exit(3)` sem a linha da catraca imprime `pronto: testes: espera: falta o rótulo afrouxa-regra do dono`. Saída final: 1 por causa do corpo vazio da sonda; com corpo válido, seria 3. Sem a catraca no diff, o rc do executor sai direto (bin/forge-testes:1714). O executor normal não sai 3 (o executor de testes sai 0, 1, 2 ou 5 e o paralelo 0, 1, 2 ou 128+n). Por isso o problema só aparece com um teste que encerra o processo. O efeito é só no texto: a espera em lugar de reprovado, sem nunca liberar. Severidade: informativa. Correção mínima: `espera` exigir também `"forge-testes: espera:" in saida`. Esforço: P. Dono: tech-lead.

**Mutantes realinhados: seguem matando.** Rodei à mão numa cópia do head (`git archive`), sem cache de bytecode, aplicando cada troca e rodando os testes da spec. `forge-mutante` foi recusado pelo semáforo da máquina (carga acima do teto). Resultados:
- `tests/mutantes/v0481-d2-resto.json`: os 3 realinhados (o `if rc:` do stderr, a escolha não verificável com rc 2 e o `2 if nao_verificaveis`) foram mortos.
- `tests/mutantes/v0481-d2-resto-2.json`: o realinhado (o `ok` com rc 0) foi morto.
- `tests/mutantes/v0481-d2-resto-4.json`: o realinhado (o texto não verificável com rc 2) foi morto.
- `tests/mutantes/v049-pronto-espera-rotulo.json`: os 8 mutantes foram mortos.
- Cada trecho `de` aparece uma vez só no arquivo, e `forge-mutante --conferir --base 9fc80bf2` dá "o trecho de cada spec do diff está no lugar". Os jobs de mutação do CI, um por spec do diff, estão em success.
- Os realinhamentos mantêm a mesma guarda: só mudou a âncora, por causa dos parênteses e do comentário novos. Nenhum ficou mais fraco: a troca de cada um continua sendo a da versão anterior.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, `tests.test_forge_pronto` (47 testes, OK), mutação manual (13 mortos de 13), `forge-mutante --conferir`, a sonda do A1 e o CI do head. Lacunas: gitleaks, Semgrep e zizmor não estão no PATH. Sem impacto: o diff não toca em segredo nem em workflow.
