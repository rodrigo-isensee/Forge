---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-clone
commit: 1bc1c782382ea0ad605c2ff0eff7c64d9f409baf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (E1.1711, PR 1417, PR-3b do CATRACA-APROVADO-FORJADO-SEM-AUTORIA, rodada 4)

Gatilhos: autoria de parecer (M9.1, M9.2), pasta de controle (M4.1), config git lida do disco, decisão "é o Forge" do `publicar` (N8, N11), afrouxamento da ADR 0019 (D-4).

- ci: 1bc1c782382ea0ad605c2ff0eff7c64d9f409baf verde

## Resumo
Esta é uma volta por delta. Li `forge-check parecer delta` (bed8a7b0..1bc1c782). No meu domínio entra só `bin/forge-check:1550-1573`; os testes e o arquivo de mutantes ficam fora do domínio, mas eu os rodei. Depois de 1bc1c782 há só o commit do parecer de review (36e59831). O CI do 1bc1c782 está verde: o run 49055004508 (suíte, bateria e instalação) e o Catraca 49055052080.

Estado do achado da rodada 3:
- A3: fechado. `origin_do_forge` (`:1566-1573`) agora tira a âncora do `repository` do manifesto do plugin que roda (`PLUGIN`, `:201`, ou seja, o `forge-check` instalado, não o clone). Ela é normalizada por `pareceres.REMOTO`, a mesma tupla que o `publicar` usa como destino (`forge_pareceres.py:391`). Três casos dão "é o Forge" (falha fechada): âncora ilegível, `origin` do clone ilegível e `origin` igual à âncora. A lista da área virou só um "ou" a mais (`:1573`), que só faz recusar mais. Com o `origin` do Forge, o registro só é lido quando `pai == area_do_forge()` (`:1545`, `:1582`); em qualquer outro caso, `[]` (`:1583-1584`).

Sondas S1 a S3 rodadas de novo: agora elas são os 9 subTests de T1. Os 9 recusam no 1bc1c782 (rc 1, "autoria: sem registro", nenhum POST). Com o `bin/forge-check` do bed8a7b0, os 9 caem, o que prova que medem a mudança. Os 30 testes de `tests/test_autoria_clone.py` passam. O `forge-mutante` de `tests/mutantes/v049-e1819-3b-8.json` mata 3B-M60 a M64.

D-4 (dono, 2026-12-12 21:47): continua dentro. Uma cópia do Forge só é reconhecida na área liberada da casa do `pwd`. As de projeto valem só no `.forge/wt` com `versao` e com `origin` legível que não é o do Forge. Fora disso, nenhum registro é aceito. O `origin` que decide é o mesmo que escolhe o repositório do POST, então trocá-lo para escapar da âncora também desvia a publicação para outro repositório, e a conta da sessão precisa ser a dona dele (M1.4). Formas de URL fora de `REMOTO` (porta, `ssh.github.com:443`) não casam e caem na falha fechada. **Aprovado.**

## Riscos aceitos e ferramentas
Nenhum risco aceito. O resíduo do lado projeto (o `cp -r` de uma pasta `run` para o `.forge/` de um projeto) fica como na rodada 2, coberto pela D-4 e pelo G4. A âncora vale o que vale o código que roda: um `forge-check` do próprio clone, executado à mão, decide o que quiser. Isso está fora deste controle, como em todos os outros.
Ferramentas usadas: leitura, o harness `AutoriaDeClone` do PR e o `forge-mutante` local. Não fiz nenhuma varredura externa.
