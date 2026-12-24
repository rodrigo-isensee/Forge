---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-contribuicao-git-neutro
commit: e10aebd39d220cdddfbc91cb16cf7b795efd8563
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-contribuicao-git-neutro

Etapa E1.3845, PR 1722. O revisor não escreveu o código.

## Parecer
Aprovado, sem achados.

- **Código:** uma opção a mais na leitura das linhas adicionadas (`scripts/verificar-contribuicao.sh:40`). Ela fixa o comportamento padrão do git, de modo que a leitura depende menos da configuração da cópia. O resto do script não muda.
- **Mapa de testes:** `bin/forge-testes` leva o script ao teste novo.
- **Teste e mutante:** o teste roda o script de verdade num repositório descartável e confere antes que a própria montagem prova algo. O mutante declarado em `tests/mutantes/v049-contribuicao-git-neutro.json` cobre a linha mudada; a mutação passou no CI.
- **Tamanho e registro:** duas linhas de código fora dos testes, um comportamento só, com fragmento em `changelog.d/`.

## Mesmos achados num diff comum
Sim. Rodei a versão da base e a do head sobre o mesmo diff, com segredo em arquivo de texto, em nome com acento e em arquivo binário, caminho pessoal, `.env` e `.env.example`. As duas deram a mesma saída e o mesmo código: cinco achados, com o `.env.example` fora. Repetido com quatro configurações de diff do git, o resultado seguiu igual entre as duas versões.

afrouxamento real: não. Os padrões procurados, as exceções e o código de saída são os mesmos, e a opção fixa o padrão do git.

## Provas
- `python3 -m unittest -v tests.test_contribuicao_git_neutro`: 2 testes, OK.
- A suíte inteira e a mutação ficaram no CI (`gh pr checks 1722`), sem nova rodada local.

- ci: e10aebd39d220cdddfbc91cb16cf7b795efd8563 verde
