---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-status-linha-filtrada
commit: c06808bdaf4bbb43cfec495d4d425f484a3fc41b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049-status-linha-filtrada (PR 1688, E1.3516)

Escopo lido: o diff de 1976c763d a c06808bda (4 arquivos; 4 linhas trocadas em `bin/forge-status`), o `bin/forge-status` inteiro e quem lê a saída dele.

## Parecer
Aprovado, sem achados. O código faz o que o cartão STATUS-LINHA-SEM-FILTRO pede: em `linhas`, a linha montada passa inteira por `sem_controle`, com o nome do arquivo e o título da seção.

**Afrouxamento real: não.** O filtro só ganhou caracteres; nenhum teste, mutante ou regra saiu.

**Alguma saída lida por outro programa muda?** Não, para dado sem U+2028 e U+2029. Comparei o filtro da base e o do head em todos os caracteres Unicode, fora os substitutos: só esses dois mudam, e cada um vira um espaço, sem mudar o comprimento.
- `--agentes`: o único programa do repositório que lê a saída é o `bin/forge-vigia` (`vivos`), que casa id, papel e branch. Por leitura, só uma branch com U+2028 ou U+2029 no nome deixaria de casar com a do PR, como já ocorria com U+202E. A descrição do agente fica depois do trecho lido.
- `--maquina`: não achei programa que leia a saída; é visão para o dono.

**O corte de 60 segue só na frase do histórico?** Sim. `ultimo[2][:CORTE]` vem antes do filtro e, como a troca é de um caractere por um, cortar antes ou depois dá o mesmo texto. O teste do corte fixa os dois lados: nome de 83 caracteres inteiro e frase de 61 cortada em 60.

**Provas executadas**
- `python3 -m unittest tests.test_forge_status` no head: 16 testes, OK.
- Testes novos contra o `forge-status` da base: os três ataques falham e o do corte passa, como o PR diz (ele fixa comportamento que já existia).
- No head, nenhum caractere que o `splitlines` reconhece como quebra passa pelo filtro.
- Mutação do diff: check verde no CI, com a spec de 5 mutantes. Não rodei à mão.

**Já existia e não muda aqui**
- Nome de pedido com byte fora do UTF-8 encerra o `forge-status` com 1 (`UnicodeEncodeError`). Reproduzi igual na base e no head; o PR declara o caso.
- U+061C, U+FEFF e outros invisíveis seguem passando. O parecer de segurança `docs/security/v049-status-sem-controle-bidi.md` já os registrou como não exploráveis; este item cobre deles só U+2028 e U+2029.

- ci: c06808bdaf4bbb43cfec495d4d425f484a3fc41b verde
