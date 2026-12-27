---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-nome-com-controle
commit: 2c9a7e7c2c353f63cb6c72c32d6b02219182cf46
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, nomes escapados nas listas do `forge atualizar` (E900.411, PR 1806)

Aprovado, sem achado no diff. Afrouxamento real: não.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque o diff muda como o comando mostra nomes vindos do repositório.

## Achados

## Sondas

## Respostas ao brief
- **Sobra nome impresso cru nas três listas ou no aviso de configuração e hooks?** Não. Os quatro pontos passam por `mostrar` (`bin/forge-atualizar:76`, `:84`, `:290` e `:292`). Rodei a função em todos os códigos do Unicode: nenhum caractere de controle sai cru e nenhum resultado quebra a linha.
- **O nome escapado ainda deixa reconhecer o arquivo de configuração ou de hook?** Sim. Só o caractere especial vira código; pasta, extensão, acento e o resto do nome saem como são. Na sonda, os quatro arquivos de configuração e de hook apareceram na lista e no aviso, inclusive os dois com caractere de controle no nome.
- **Afrouxamento real: não.** O diff não mexe na decisão de recusar ou seguir, nem em regra ou teste existente. O aviso passa a alcançar mais arquivos: a escolha usa o nome inteiro, antes de escapar, e inclui o de nome com acento.

## O que foi conferido
- A leitura dos trazidos mantém as proteções da leitura anterior (monitor de arquivos desligado e sem entrar em submódulo) e não passa nome de arquivo a nenhum comando.
- A lista e o aviso saíram iguais com as opções de cor e de aspas do git mudadas na config do projeto.
- Módulos `tests/test_atualizar_nome_na_recusa.py` e `tests/test_atualizar_git_neutro.py` no head revisado: 42 testes verdes aqui.
- CI do head revisado (run 51884908138): as 10 partes da suíte, a instalação e a mutação da spec do diff verdes; falta só a etapa que espera o parecer.

## Limites
- A sonda chamou `mostrar` e `trazidos` direto; o comando `forge atualizar` inteiro não foi rodado aqui, foi lido.
- A lista de arquivos em conflito está fora desta etapa e não foi avaliada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sonda em repositório descartável e o CI; nenhuma varredura adicional foi rodada.
