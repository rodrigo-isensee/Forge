---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-rede-do-forge-check
commit: a5b4d4833f7dc797b14f62a703aaa02efe178e47
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, rede do git do forge-check pela configuração do usuário (E900.61 e E900.101, PR 1743), 3.ª rodada

- ci: a5b4d4833f7dc797b14f62a703aaa02efe178e47 verde

## Achados

- A1 (recomendado) bin/forge_pareceres.py:443 · falta o espaço depois do `=` em `pares =[`; o delta trocou `pares = [` por essa forma. Só formatação

## Parecer
Aprovado. O delta corrige o que a segurança reprovou, sem achado bloqueante.

afrouxamento real: não. Comparado com a develop, o `ls-remote` e o `fetch` só ficam iguais ou mais fechados. A recusa de protocolo do usuário, do ambiente ou da cópia vale como na base, e a cópia deixa de poder reabrir o que o usuário fechou. Nenhum teste perde caso ou asserção.

**Correção da minha rodada anterior:** ela dizia "não" para o commit `35f9e2363935a76f464d23892fe5a53f8c535485`, e estava errada num ponto: não vi que a lista fixa de protocolos anulava a restrição escolhida pelo usuário. Este delta fecha esse ponto.

**Delta lido:** `35f9e2363935a76f464d23892fe5a53f8c535485..a5b4d4833f7dc797b14f62a703aaa02efe178e47`, inteiro no domínio do review: `bin/forge_pareceres.py`, o fragmento, três specs e dois arquivos de teste.

**A leitura anterior vale para o resto?** Sim. `bin/forge-check` e `bin/forge-testes` não mudaram desde o commit aprovado. No `rede_do_usuario`, a separação por escopo, os valores padrão e a ordem do ajudante de credencial são os mesmos; reli só as linhas que o delta toca.

**A função nova está clara e no lugar certo?** Sim. `protocolos_de_rede` tem 8 linhas com a docstring, não roda processo e recebe a config já lida, ao lado de quem a chama. A docstring diz por que a política é lida ali: a lista faz o git ignorar as chaves `protocol.*`. O `rede_do_usuario` está denso, mas cada passo tem motivo escrito, e dividir agora não o deixaria mais simples.

**Tamanho:** 71 linhas acrescentadas em `bin/` (12, 2 e 57), como o corpo do PR diz, dentro do teto de 150 e com um comportamento só.

**Os dois testes ajustados provam o que provavam?** Sim.
- `test_aviso_so_na_falha_e_so_com_o_nome_da_chave`: segue exigindo silêncio no sucesso, uma linha só na falha e nenhum valor. Ficou mais forte: confere a lista inteira de nomes, com três formas de endereço em vez de uma e uma chave de `remote`, e exige que o endereço e as chaves de protocolo e de desvio não apareçam.
- `test_rede_do_usuario_troca_so_o_que_a_copia_define`: só muda a forma esperada de dois nomes. As asserções sobre opções, ordem da credencial e argumentos são as mesmas.

**Os dois casos mais fechados que a base estão declarados?** Sim, no corpo do PR; o fragmento traz a regra geral. Conferi num servidor local, com desvio de http para http e git 2.53.0:

| `user` em | git comum | `git()` deste commit |
|---|---|---|
| nenhum | segue | segue |
| só http | não segue | não segue |
| só https | segue | não segue |
| http e https | segue | não segue |
| `protocol.allow` | segue | não segue |

O corpo não cita a linha "http e https", que é o segundo caso escrito de outra forma. Não pede volta: a regra geral, "com `user` para http ou https não seguem desvio", já a cobre.

**Specs 3, 4 e 5:** 18 mutantes, lidos contra os testes que apontam. Cada um troca a guarda que cita, e a queda esperada vem dela. Nenhum rodou aqui nem na máquina do autor; a prova é a mutação do CI, verde nas cinco specs deste commit, em que mutante sobrevivente reprova o job.

**A `catraca` vermelha:** é de rodada antiga. A 51718358079 falhou só no passo "Rodada mais nova no mesmo head decide", porque a 51718383807 começou 12 segundos depois no mesmo commit. A mais nova está verde e espera só o rótulo do dono, pedido porque o PR toca arquivos de controle.

**Testes rodados aqui:** `tests.test_git_neutro.RedeDoUsuario` e `tests.test_forge_pareceres.GitLidoSemProgramaDaCopia`: 64 testes, OK.

**CI do commit revisado:** as dez partes da suíte, a mutação das cinco specs, a instalação e a bateria verdes (rodada 51718358121). Pendentes só as esperas do parecer e do rótulo.
