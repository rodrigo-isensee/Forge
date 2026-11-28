---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-changelog-versao-valida
commit: 410c18752ff16d9057c2940392ef251ccef94543
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (#975, CHANGELOG-RELEASE-VERSAO-VALIDA), 1ª rodada

E14.29, 1ª rodada completa no head 410c1875 (base develop 127904fe). Lido: o diff inteiro (`bin/forge-changelog`, `tests/test_changelog.py`, `tests/mutantes/v048-changelog-versao-valida.json`, fragmento do changelog) e, fora do diff, `release`, `ler_manifestos`, `conferir_caminho` e `anexar` em `bin/forge-changelog`.

## Gatilhos
Gatilhos: código de controle da release (bin/forge-changelog grava o manifesto e o CHANGELOG.md que o CI confere).

## Achados
- A1 (bloqueante) bin/forge-changelog:202 · a recusa de zero à esquerda se dribla com dígito não ASCII: \d da linha 200 aceita dígitos Unicode, `0.4.٠٩` passa (rc 0) e grava a versão no manifesto; o mesmo \d na linha 181 aceita versão atual não ASCII. Correção: [0-9] (ou re.ASCII) nas linhas 181, 200, 202 e 272, e teste.

## Sondas
- S1 · release 0.4.٠٩ 2026-02-02 (zero e nove arábico-índicos; manifesto 0.3.0, um fragmento) · espera: rc 1, zero à esquerda, nada gravado · obtido: rc 0, manifesto {"version": "0.4.٠٩"}, CHANGELOG.md alterado, fragmento apagado
- S2 · release １.０.０ 2026-02-02 (dígitos de largura total) · espera: rc 1, Versão no formato X.Y.Z, nada gravado · obtido: rc 0, manifesto {"version": "１.０.０"} e fragmento apagado

## Detalhe dos achados
**A1.** Evidência: `bin/forge-changelog:200` (`re.fullmatch(r"\d+\.\d+\.\d+", ...)`, anterior ao delta, mas é a porta de que a guarda nova da linha 202 depende), `bin/forge-changelog:202` (o padrão `(?:^|\.)0\d` só casa o `0` ASCII, então `٠٩` passa) e `bin/forge-changelog:181` (`versao_atual`, nova, com o mesmo `\d`: manifesto `٠.٣.٠` passa como X.Y.Z, e a falha fechada declarada não fecha). Em padrão de texto, o `\d` do módulo de expressões regulares casa qualquer dígito decimal Unicode, e o `int()` os converte, então a comparação "maior que a atual" funciona e a versão hostil é gravada como está. Caminho: quem roda a release (o `tech-lead` ou um agente) passa uma versão colada ou gerada com dígitos não ASCII; a release grava o manifesto, o CHANGELOG.md e apaga os fragmentos com uma versão que o SemVer não reconhece e que a tag `vX.Y.Z` não reproduz. Não há atacante externo (a entrada é o argumento local), mas é um requisito provado furado da guarda que este PR entrega, e o brief pede a recusa de versão hostil. Severidade: baixa. Correção mínima: trocar `\d` por `[0-9]` (ou passar `re.ASCII`) em `bin/forge-changelog:181`, `:200`, `:202` e `:272` (`anexar`, mesma porta), e um caso no teste de formato com `0.4.٠٩` e `１.０.０` recusados sem mexer (o `_recusada_sem_mexer` já serve), mais um em `test_versao_atual_fora_de_x_y_z_recusa_a_release_sem_mexer` com o manifesto `٠.٣.٠`. Esforço: P. Dono: `tech-lead` (autor do E14.22).

Família varrida (o resto da recusa está certo; sondas numa cópia descartável com manifesto 0.3.0 e um fragmento, conferindo `git status` depois de cada uma): `+1.0.0`, ` 1.0.0`, `1.0.0 `, `1.0.0` com quebra de linha no fim, `1.0.0.0`, `1.0`, `1.0.0-rc` dão rc 1 "Versão no formato X.Y.Z" sem gravar; `-1.0.0` é recusado pelo analisador de argumentos (rc 2) sem gravar; `0.47.09` e `00.48.0` dão rc 1 "zero à esquerda"; `0.2.9` dá rc 1 "não é maior que a atual"; `0.3.0` cai antes, na recusa da entrada repetida do CHANGELOG.md. Toda recusa nova vem antes da primeira escrita (`bin/forge-changelog:241`), e `versao_atual` lê o manifesto da raiz depois de `ler_manifestos`, que já recusou link, caminho fora da raiz, JSON inválido e chave repetida. A falha fechada com a versão atual fora de X.Y.Z é a decisão técnica do PR e está coberta por teste e pelo mutante M4.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Testes rodados no head: `tests.test_changelog`, 97 testes, OK. Suíte inteira: CI do #975 no 410c1875 ainda pendente na hora do parecer (parecer reprovado não depende dele). Ferramentas ausentes no PATH (lacuna, não instaladas): varredor de segredo e SAST; o delta não toca workflow, dependência nem segredo.
