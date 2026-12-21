---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-retomada
commit: c7fe234870f5487d5ebce97636445db15ee22584
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 E1.3234, PR 1647 (COPIA-APAGA-AO-ENVIAR, corte P5b: M10 e M14 item 2)

Primeira rodada. Revisei o diff `477548e9..c7fe2348`: `hooks/agentes.py`, o teste novo, três fixtures, três specs de mutante, o fragmento de changelog e `docs/hooks-fixtures.md`. O requisito vem do modelo de ameaças `docs/security/ameacas/v049-copia-apaga-ao-enviar.md`, linhas A10 e A14 (M10 e M14 item 2, testes T10 e T16 b e c).

## Gatilhos
Gatilhos: hook de controle do Forge (o `agentes` recusa o disparo e a retomada), git rodado pelo hook fora do sandbox numa pasta que o brief nomeia.

## Achados
- A1 (bloqueante) hooks/agentes.py:1017 · M14 (2) incompleto: a retomada só confere o brief com "(já criada)". O autor de brief "(novo)" (o 1.º de cada branch) criou a cópia; quando ela sai, o SendMessage passa (S1) e ele cai na pasta sumida (A14a). Na retomada, conferir também a forma "(novo)" (COPIA_DO_BRIEF)

## Sondas
- S1 · Cenario de tests/test_agentes_copia_some.py com selar(frase="(novo)"), apagar_a_copia() e retomar(sha) (SendMessage ao id em autores com o brief gravado) · espera: rc=2, R-BRIEF e `brief gerar --volta` · obtido: rc=0, stderr vazio (com "(já criada)", o mesmo roteiro dá rc=2)

## Detalhe dos achados
**A1.** Evidência: `copia_sumida` (`hooks/agentes.py:1012-1024`) só procura `COPIA_JA_CRIADA` (`:974`), tanto no disparo (`:1634`) quanto na retomada (`recusar_retomada_sem_copia`, `:1052`, chamada em `:1835`). No disparo, o recorte está certo: a cópia de um brief "(novo)" ainda não existe, e recusá-la seria falso positivo. Na retomada, não: o autor já rodou o brief e criou a cópia no caminho que o brief fixa (`forge-copia clone <caminho>`, `bin/forge-check:12309-12311`). O `brief gerar` só escreve "(já criada)" quando a cópia já existe antes do disparo (`bin/forge-check:12302`). O primeiro autor de uma branch recebe, portanto, "(novo)", e é justamente ele o retomado padrão de H2-AUTOR-FICA-ATE-O-MERGE.

Caminho: o autor entrega, e a passada `--entregues` solta a cópia dele (fora do prazo do M14 (1), ou antes do P5a entrar). O Jarvis o retoma por `SendMessage`, e o hook libera (S1). O agente escreve no caminho sumido, a ferramenta Write recria as pastas, e o git ali acha o repositório do quadro (A10) ou, com o cwd da sessão, o principal (A14a). O `git commit -a` leva mudanças que não são dele. É o cenário que o M14 (2) manda fechar antes do A3, e o objetivo do próprio brief do autor ("nenhum agente trabalha numa pasta que sumiu") também o cobre. Severidade: média (a do A14 no modelo).

Correção mínima: na retomada (`textos_do_autor` e `recusar_retomada_sem_copia`), conferir a cópia por `COPIA_DO_BRIEF` (as duas formas, "(novo)" e "(já criada)"). No disparo, manter `COPIA_JA_CRIADA`. Um parâmetro em `copia_sumida` (a expressão a usar) basta. Se o autor de "(novo)" nunca chegou a criar a cópia, a retomada recusa e manda `brief gerar --volta`, o que é o lado seguro. Testes: retomada com brief "(novo)" e a cópia apagada recusa; com a cópia presente e na branch, libera; o disparo de "(novo)" sem a cópia continua liberando. Mutante: trocar a expressão da retomada de volta para "(já criada)" tem de morrer. Esforço: P. Dono: `tech-lead`.

**Conferido sem achado.**
- M10 (disparo): `hooks/agentes.py:1632-1634` só confere depois do selo aceito, e a recusa tem a ordem `brief gerar --volta`. Testes: `Disparo` (apagada, pasta recriada fora de cópia, link, outra branch, parecer, sem a frase, sem branch, sem selo).
- M14 (2) para "(já criada)": a recusa vem antes da reserva (`:1835`), e o teste `test_copia_apagada_recusa_e_nao_reserva` mostra que a reserva não sobra. Só contam os briefs do id retomado, com o sha256 gravado (`:1039-1049`).
- Pasta recriada (A10): `repositorio_proprio` exige o topo de uma worktree registrada, então a pasta recriada dentro do quadro não passa, nem com a sessão no quadro. O link é recusado antes do git (`:1021`).
- Git do hook fora do sandbox numa pasta escolhida pelo brief: passa pelo `git()` único do `forge-check` (variáveis `GIT_*` limpas, configuração neutra, filtros zerados, limite de tempo). O brief é selado pelo Jarvis, então o agente não escolhe a pasta.
- Mensagem: caminho e branch passam por `sem_controle` e são cortados (`:1024`), sem forjar linha.
- Erro libera e fica registrado (`:1029-1032`, `:1058-1060`). Aceitável aqui: a ameaça é acidente (T, D), não um agente hostil, e o selo já barrou o brief falso. O modelo não pede falha fechada no M10.
- Transição (fica como nota): autores gravados antes deste corte não têm `briefs` e são retomados sem a conferência até a próxima parada. Isso fecha sozinho.

**Suíte:** CI do head `c7fe2348` (run 50894059454): as dez partes da suíte, a instalação, a catraca e a mutação das três specs do diff estão verdes. Só `bateria (espera parecer)` está pendente, à espera dos pareceres.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff e do modelo de ameaças, a sonda S1 (herda `Cenario` do teste novo, num diretório temporário, sem rede) e `gh pr checks 1647`. Faltam no ambiente gitleaks, semgrep, osv-scanner, zizmor e actionlint. É lacuna, mas o diff não traz segredo, workflow nem dependência.
