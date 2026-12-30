---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: 12486b4546813f2fef6afb9881c184fc34aae634
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, etapa E900.975 (PR 1986, volta 1)

Gatilhos: controle do Forge (hook de portão)

Resumo: a forma https, a forma sem os dois-pontos e a config do ambiente estão fechadas. Na forma ssh, a parte do usuário ainda aceita caracteres que o git trata antes de achar o host, e a conferência e a leitura do remoto podem discordar. O A1 segue aberto nessa parte.

afrouxamento real: não. O delta só recusa mais: a forma do endereço ficou mais estreita, a conferência passou de uma para duas leituras e a falha segue recusando. O que resta do A1 já existia na base.

## Achados
- A1 (bloqueante) bin/forge_pareceres.py:23 · na forma ssh, com e sem esquema, a parte do usuário ainda aceita caracteres que o git trata antes de achar o host: o origin passa na conferência e a leitura não fica presa ao repositório esperado. Já existia na base; o requisito da etapa pede que não ocorra. Reproduzido.

## Sondas
- S1 · promoção honesta em cópia de brinquedo, com o origin ssh com esquema e caractere codificado na parte do usuário · espera: rc=2, recusa pelo origin · obtido: rc=0, sem recusa
- S2 · promoção honesta em cópia de brinquedo, com o origin ssh, com e sem esquema, e delimitador de host na parte do usuário · espera: rc=2, recusa pelo origin · obtido: rc=0, sem recusa

## Detalhe dos achados
Delta lido: `3e71d7433b9651f39dc5171bb6771763424d7439..12486b4546813f2fef6afb9881c184fc34aae634`, em `bin/forge_pareceres.py` e `hooks/parecer.py`.

**A1, aberto em parte.** Severidade média: exige escrita na config da cópia e um servidor ssh que a máquina do usuário aceite; as conferências do PR e dos pareceres seguem valendo. Fechado no https e na forma sem os dois-pontos: as sondas da volta anterior, refeitas, recusam sem nenhum pedido ao outro host. Falta o ssh, que a rodada anterior não listou. Correção mínima, em `REMOTO`:
- no ssh, com e sem esquema, o usuário só com letras, números, ponto, hífen e sublinhado, sem começar por hífen;
- com esquema, só `/` depois do host; sem esquema, só `:`;
- no https, o usuário fica como está (a senha codificada é legítima, e o git lê o host certo);
- teste de cada forma recusada pelo hook, e as legítimas de hoje seguem aceitas.

Conferi uma forma assim contra as sondas e as formas legítimas: recusa todas as primeiras e aceita todas as segundas. Esforço P. Dono: autor do PR. O detalhe das sondas foi entregue no relatório.

**A2 fechado.** O endereço é conferido também com a config do ambiente que a leitura aceita (`hooks/parecer.py:1091`); a sonda anterior recusa sem pedido ao outro host. Testes `test_desvio_no_ambiente_da_sessao` e `test_ambiente_que_conserta_o_origin_da_copia_nao_basta`.

**Exceção declarada no `origin_do_forge` (`bin/forge-check:1623`): não abre nada novo.** Comparei a forma de antes e a de agora em 30 combinações de origin da cópia e de outro clone da área:
- a cópia com o endereço do Forge conta como Forge em todas, antes e agora;
- a cópia com endereço fora da forma passa a contar sempre como Forge, o lado mais restrito;
- só uma combinação deixa de contar: a cópia de outro repositório, quando o outro clone tem a forma sem os dois-pontos. Quem escreve esse endereço já conseguia o mesmo resultado antes, com qualquer outro endereço válido ali, e o git não lê o remoto por essa forma.

**Conferido sem achado:**
- A causa da falha vem de um registro do git em pasta temporária só do usuário, apagada no fim; a mensagem não mostra endereço nem credencial (`hooks/parecer.py:1053` a `1082`).
- Leitura que falha, prazo vencido e erro do sistema seguem recusando; o vigia do hook segue cobrindo a soma dos prazos.
- `python3 -m unittest -q tests.test_hook_parecer_git_limpo`: 15 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta, o módulo de teste e sondas locais em repositório e remoto descartáveis. O CI deste head estava em andamento na emissão; a reprovação não depende dele.
