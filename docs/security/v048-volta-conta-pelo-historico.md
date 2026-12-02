---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-volta-conta-pelo-historico
commit: 6d9ccfa9962846e4bf301db51f03ce5bebcb51ac
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (contagem de voltas pelo Histórico; E14.1273, revalidação da volta 1 do PR 1127)

Delta lido (`forge-check parecer delta`, dbc64774..6d9ccfa9): no domínio, só `bin/forge-check` (`voltas_da_branch`, `corrigir_a_numeracao`, a ordem em `conferir_volta`); testes e mutantes lidos como prova. A rodada anterior fica no git (105f26c1, ffe749fb, 80403157).

## Gatilhos
Gatilhos: controle de processo protegido (`bin/forge-check`, contagem de voltas do `R-QA`).

## Achados
- A4 (bloqueante) bin/forge-check:5152 · o próprio sai da contagem pelo caminho, sem prova: o brief à mão gravado sobre o nome de uma volta selada (apagada ou não) vira o `proprio` e some, e a conferência aprova sem a restrição da 3.ª volta (S6). Correção: pular o próprio só com o sha dele nos selos do nome.

## Sondas
- S6 · voltas 11 e 12 seladas e apagadas; brief à mão `volta 1` sem a restrição gravado como `<pedido>-dev-exemplo-12.md` e conferido · espera: `volta: Entregar (volta 3 do item) sem`, reprovado (como no nome -13) · obtido: rc 0, `volta: ok`, aprovado

## Detalhe dos achados
- **Anteriores:** A1 (link para o próprio) fechado: `is_symlink()` antes do `resolve()` (5152), teste `test_link_para_o_proprio_nao_sai_da_contagem` (S4); o link relativo e o hardlink para o próprio também contam (sondas avulsas, reprovados). A2 (selado lido sem o sha do selo) fechado: o conteúdo só é lido se o sha256 está entre os selos do nome (5154-5155); testes `test_volta_sem_volta_de_ou_vazia_conta` (S1: sem `Volta-de:` e 0 bytes), `test_volta_trocada_por_link_conta` (S2), `test_sobrescrita_com_qualquer_texto_conta_como_volta`; trocar a `Branch:` cai no mesmo sha. A3 (linha do Histórico apagada) segue aberto, tratado no #1128, fora deste parecer por decisão do chamador.
- **Família no delta:** apagado, pasta, link (absoluto, relativo, em laço: `is_file` falso, sem `resolve`), hardlink, sobrescrito, truncado, cabeçalho editado: contam. Fila nomeada não é aberta (`is_file`). Ilegível por permissão levanta exceção: falha fechada. A cópia restaurada byte a byte volta a ser lida (sonda de controle). A mensagem nova (`corrigir_a_numeracao`) passa os nomes por `nome_seguro(sem_controle())` e corta em 5: sem injeção na saída.
- **A4** · evidência `bin/forge-check:5152` (o teste do próprio vem antes da prova do sha, 5154-5155) e o `proprio` vindo do caminho do brief conferido. Caminho: o jarvis, para conferir um brief à mão sem a restrição da 3.ª volta, grava-o no nome de uma volta selada (o padrão `<pedido>-<destino>-<n>.md` aceita o nome); a volta selada desse nome sai da contagem e a conferência aprova. Fora do nome selado, o mesmo brief é reprovado (controle). Severidade: média (contorno de portão do processo por agente local). Correção mínima: em `voltas_da_branch`, ler e provar o sha antes; pular só quando `arq` é o próprio e o sha dele está em `shas[nome]` (o próprio é a volta selada intacta); o próprio com sha fora dos selos conta como sem prova. Teste de abuso com a S6. Esforço P. Dono: autor da branch.

## Parecer
- ci: 6d9ccfa9962846e4bf301db51f03ce5bebcb51ac verde
- Abuso: `python3 -m unittest tests.test_volta_conta_pelo_historico tests.test_brief_volta_selada` rodou 24 testes OK no clone de revisão; `forge-mutante tests/mutantes/v048-volta-conta-pelo-historico.json` matou M1 a M7. A S6 e as sondas de controle (nome novo, hardlink, link relativo, cópia restaurada) rodaram como teste avulso fora do repositório, sobre a base `_Base` do teste novo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei o `forge-check parecer delta`, as sondas, os módulos de abuso, o `forge-mutante` e o `gh pr checks`. O delta não traz credencial, dependência nem workflow.
