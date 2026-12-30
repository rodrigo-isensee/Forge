---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: 3e71d7433b9651f39dc5171bb6771763424d7439
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, etapa E900.961 (PR 1986)

Gatilhos: controle do Forge (hook de portão)

- ci: 3e71d7433b9651f39dc5171bb6771763424d7439 verde

Resumo: a leitura do remoto deixou de rodar programa definido pela cópia, e a recusa não mostra o endereço nem a credencial. Falta um requisito da etapa: a conferência do endereço e a leitura do remoto ainda podem discordar na forma https.

afrouxamento real: não a partir da config da cópia, que é o alcance da etapa; há um ponto estreito no ambiente do próprio hook (A2), sem caminho a partir da cópia. Com a A2 corrigida, nenhum.

## Achados
- A1 (bloqueante) hooks/parecer.py:1067 · a forma aceita do endereço é mais larga que a leitura do git no https: um origin fora da forma normal passa na conferência e a leitura não fica presa ao repositório esperado. Já existia na base; o requisito da etapa pede que não ocorra. Reproduzido.
- A2 (recomendado) hooks/parecer.py:1067 · o endereço é conferido sem a config do ambiente do hook e a leitura do remoto a aceita; na base, nenhuma das duas a aceitava. Conferir o endereço com o mesmo ambiente da leitura. Reproduzido.

## Sondas
- S1 · promoção honesta em cópia de brinquedo, com o origin https fora da forma normal na parte do usuário · espera: rc=2, recusa pelo origin · obtido: rc=0, sem recusa

## Detalhe dos achados
**A1.** Severidade média: exige escrita na config da cópia, e as conferências do PR e dos pareceres seguem valendo. Correção mínima: a parte do usuário e a do host, na forma comum do endereço (`REMOTO`, `bin/forge_pareceres.py:22`), recusam os caracteres que encerram o host num endereço, com teste das formas https e ssh; as formas legítimas (com e sem usuário, com e sem `.git`) seguem aceitas. Se o autor preferir não tocar a forma comum, a mesma recusa cabe em `conferir_origin`. Esforço P. Dono: autor do PR. O detalhe da sonda foi entregue no relatório.

**A2.** Severidade baixa: o ambiente do hook é o da sessão do usuário, e nada na cópia o altera. Correção mínima: ler o endereço pelo comando de rede do `git()` comum, que usa o mesmo ambiente da leitura. Esforço P. Dono: autor do PR.

**Conferido sem achado:**
- Programa da cópia não roda na leitura do remoto: ssh, programa remoto, ajudante de credencial, pergunta de senha, apelidos, ganchos, monitor de arquivos, transporte próprio do remoto e config incluída (`tests/test_hook_parecer_git_limpo.py`, 7 testes verdes, e sondas próprias).
- Troca de endereço pela reescrita da cópia: recusada. Proxy, certificado e resolução de nome definidos na cópia: não valem.
- Mensagem de recusa: sem endereço nem credencial, com o endereço certo e com o errado (`hooks/parecer.py:1051` a `1073`).
- Erro, código diferente de 0 e prazo vencido recusam (`hooks/parecer.py:1055` e `1057`); o prazo menor só antecipa a recusa.
- A mudança no teste existente troca o escopo do programa falso, sem tirar asserção.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff, o módulo de teste novo e sondas locais em repositório e remoto descartáveis, comparadas com a base; suíte e mutação são as do CI.
