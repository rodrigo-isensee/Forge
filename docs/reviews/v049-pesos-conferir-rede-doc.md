---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-conferir-rede-doc
commit: 6065dfc3ee6ec42cccbe71d697a39256173f8a09
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 motivos de chave antes do erro da API no --conferir (#1592, PESOS-CONFERIR-REDE-DOC, E1.2848)

1.ª rodada sobre 6065dfc3, diff inteiro contra a develop (base 573b5309): `scripts/pesos-do-ci.py` (+10/-3), `tests/test_pesos_do_ci.py` (+14), `tests/mutantes/v049-pesos-conferir-rede-doc.json` (um mutante), `skills/trabalho-em-paralelo/ritmo-e-corte.md` (uma linha), fragmento `changelog.d/v049-pesos-conferir-rede-doc.md`. Um commit para o item E1.2845, um comportamento, bem abaixo do teto H1.

- ci: 6065dfc3ee6ec42cccbe71d697a39256173f8a09 verde
- checks lidos: `gh pr checks 1592` (run 50377863573, headSha 6065dfc3), as 10 partes da suíte, instalação, passos, verificações longas, teto de pulados, mutação (lista das specs e specs do diff), catraca (conferência) e árvore provada em pass; só `bateria (espera parecer)` pendente, que espera este parecer.
- ferramenta: o job `mutação (specs do diff)` com `tests/mutantes/v049-pesos-conferir-rede-doc.json` passou no CI. Local, o `bin/forge-mutante` recusou pela carga da máquina (nada rodou); repeti o mutante à mão numa cópia em scratch (tirar a chamada `acusar(motivos)` de `scripts/pesos-do-ci.py:270`): o teste novo cai, e o módulo tem 2 falhas.
- testes afetados: `python3 -m unittest tests.test_pesos_do_ci` (ambiente limpo): 34 OK. O teste novo, contra o script da base 573b5309, cai (FAILED), como o PR diz.
- afrouxamento real: não

## O que foi lido
- Cartão E1.2845 no pedido: motivos de chave impressos antes do erro da API, saída 1 como hoje, teste que cai sem a mudança, a linha da marca na skill dizendo rede e `GH_TOKEN`, sem tocar os trechos protegidos. Tudo isso está no diff, e nada além. Fecha A1 e A2 do review do #1276 (`docs/reviews/v049-pesos-conferir-rc1.md`).
- `acusar` (scripts/pesos-do-ci.py:247) só fatora o laço de impressão que existia; o texto da linha não muda. No `--conferir`, os motivos de chave saem antes do `coletar` (:270) e os de peso fora do medido depois (:276-277); `motivos += fora` mantém o rc 1 com qualquer motivo. Arquivo que não é objeto: imprime `arquivo não é um objeto` e sai 1, como antes, sem ir à API.
- Com a API fora, o `except Exception` segue imprimindo só o nome da classe do erro, sem detalhe que traga o token. Nenhuma guarda (`if`, `return` de erro, `raise`) foi mudada ou criada; o mutante declarado cobre a única linha de comportamento nova.
- Teste: pesos com `test_fantasma`, leitor que levanta `OSError`; afirma rc 1, a chave e `erro ao ler a API (OSError)` no stderr. A ordem fica implícita (o erro corta o fluxo antes de qualquer outra impressão de motivo), suficiente.
- Quem chama o `--conferir`: só o passo manual da marca de versão; nenhum workflow, hook ou pre-push. A mudança da ordem das linhas no stderr não alcança leitor por máquina.
- Skill: a linha 60 ganha "e lê a API: exige rede e `GH_TOKEN`", sem remover texto; nenhum trecho de `invariantes` em `tests/config.json` cita esse passo. Não afrouxa regra, portão, limite nem rótulo (`R-FLUXO`, `R-CUSTO`: só leitura da API pública, sem serviço pago).

## Parecer
Aprovado. Faz o que o cartão PESOS-CONFERIR-REDE-DOC pede, sem mais: o diagnóstico do `--conferir` com a API fora passa a trazer os motivos de chave já achados, com teste que cai na base e mutante morto no CI e à mão; a skill diz o que o passo exige. Sem achados.
