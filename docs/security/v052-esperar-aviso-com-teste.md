---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-aviso-com-teste
commit: ad7aa7ca8bfcf167730678681eeef17146e5152d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052-esperar-aviso-com-teste (PR 1771, E900.183)

- ci: ad7aa7ca8bfcf167730678681eeef17146e5152d verde

afrouxamento real: não. Contra a develop (base 26e2059e), o diff acrescenta um caso de teste, três mutantes e o fragmento, e reduz o ambiente que o auxiliar de teste entrega ao laço. As skills não mudam.

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Detalhe dos achados
Sem achados. Respostas ao brief:

- **Alguma guarda do teste ou do laço saiu ou enfraqueceu?** Não. Nenhum teste nem asserção saiu ou mudou. Os dois laços (`skills/esperar-estado/SKILL.md:22` e `skills/esperar-estado/envio-longo.md:64`) estão iguais à develop. O caso novo passa a prender a guarda `NF>1` nos dois, e a spec traz um mutante para cada um, mais uma variante no segundo.
- **A guarda esconde uma falha?** Não, pela leitura do laço: ela só ignora linha sem tabulação, e a linha de check tem colunas separadas por tabulação. Sem nenhum `pass` nem espera de parecer ou rótulo, o laço não sai verde.
- **O `gh` falso roda só em pasta temporária, sem rede?** Sim. `pasta_com_gh` (`tests/gh_falso.py`) o cria numa pasta temporária nova, apagada no fim do processo. Ele só lê e grava arquivos dessa pasta e não chama rede. A pasta vem primeiro no `PATH`, então o laço acha o falso antes de um `gh` instalado.
- **Alguma credencial do ambiente chega ao laço?** Não por variável: o ambiente tem só `PATH`, `HOME` e `LC_ALL` (`tests/test_esperar_estado.py:93`). A `HOME` é a pasta temporária, sem configuração do usuário. Antes, o auxiliar repassava o ambiente inteiro; o diff aperta esse ponto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão por leitura do diff, do auxiliar e dos dois laços, mais `tests.test_esperar_estado` rodado aqui: 31 testes, OK. Os mutantes não rodaram aqui; a prova é a mutação do CI, verde no head de código. `gitleaks` não está nesta máquina; no diff lido não há segredo.
